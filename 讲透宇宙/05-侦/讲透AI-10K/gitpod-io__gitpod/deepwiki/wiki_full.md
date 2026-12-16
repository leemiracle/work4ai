# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [components/BUILD.yaml](components/BUILD.yaml)
- [components/content-service-api/typescript/package.json](components/content-service-api/typescript/package.json)
- [components/dashboard/package.json](components/dashboard/package.json)
- [components/dashboard/src/components/UsageBasedBillingConfig.tsx](components/dashboard/src/components/UsageBasedBillingConfig.tsx)
- [components/dashboard/src/data/setup.tsx](components/dashboard/src/data/setup.tsx)
- [components/dashboard/src/index.tsx](components/dashboard/src/index.tsx)
- [components/dashboard/src/teams/TeamUsageBasedBilling.tsx](components/dashboard/src/teams/TeamUsageBasedBilling.tsx)
- [components/gitpod-db/package.json](components/gitpod-db/package.json)
- [components/gitpod-protocol/go/gitpod-service.go](components/gitpod-protocol/go/gitpod-service.go)
- [components/gitpod-protocol/go/mock.go](components/gitpod-protocol/go/mock.go)
- [components/gitpod-protocol/package.json](components/gitpod-protocol/package.json)
- [components/gitpod-protocol/src/gitpod-service.ts](components/gitpod-protocol/src/gitpod-service.ts)
- [components/gitpod-protocol/src/protocol.ts](components/gitpod-protocol/src/protocol.ts)
- [components/ide-metrics-api/typescript-grpc/package.json](components/ide-metrics-api/typescript-grpc/package.json)
- [components/image-builder-api/typescript/package.json](components/image-builder-api/typescript/package.json)
- [components/server/package.json](components/server/package.json)
- [components/server/src/auth/rate-limiter.ts](components/server/src/auth/rate-limiter.ts)
- [components/server/src/user/user-service.ts](components/server/src/user/user-service.ts)
- [components/server/src/workspace/config-provider.ts](components/server/src/workspace/config-provider.ts)
- [components/server/src/workspace/gitpod-server-impl.ts](components/server/src/workspace/gitpod-server-impl.ts)
- [components/server/src/workspace/image-source-provider.ts](components/server/src/workspace/image-source-provider.ts)
- [components/server/src/workspace/workspace-factory.ts](components/server/src/workspace/workspace-factory.ts)
- [components/server/src/workspace/workspace-starter.ts](components/server/src/workspace/workspace-starter.ts)
- [components/supervisor-api/typescript-grpc/package.json](components/supervisor-api/typescript-grpc/package.json)
- [components/ws-daemon-api/typescript/package.json](components/ws-daemon-api/typescript/package.json)
- [components/ws-manager-api/typescript/package.json](components/ws-manager-api/typescript/package.json)
- [components/ws-manager-bridge-api/typescript/package.json](components/ws-manager-bridge-api/typescript/package.json)
- [gitpod-ws.code-workspace](gitpod-ws.code-workspace)
- [install/installer/pkg/components/components-webapp/components.go](install/installer/pkg/components/components-webapp/components.go)
- [install/installer/pkg/components/components-workspace/components.go](install/installer/pkg/components/components-workspace/components.go)
- [install/installer/pkg/components/ws-manager-mk2/tlssecret.go](install/installer/pkg/components/ws-manager-mk2/tlssecret.go)
- [install/installer/pkg/config/versions/versions.go](install/installer/pkg/config/versions/versions.go)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



This page provides a technical overview of the Gitpod codebase, focusing on its architecture, major systems, and the relationships between key code entities. Gitpod is a platform for ephemeral, cloud-based development environments, orchestrated from Git repositories.

This overview is intended for developers and maintainers who need to understand the high-level structure and the main code constructs that implement the system. For details on specific subsystems, see the linked documentation pages for each area.

---

## High-Level System Architecture

Gitpod is built as a modular, microservices-based platform. The architecture is organized into several layers:

- **Frontend Layer**: User interfaces (React dashboard, authentication UI, workspace creation UI)
- **API Gateway Layer**: Main backend API (`GitpodServerImpl`), public API server, WebSocket manager
- **Core Services**: Workspace management, user/account management, project/repository management, authorization
- **Workspace Runtime**: Node-level operations (`ws-daemon`), runtime supervisor, IDE backend plugins
- **Infrastructure**: Kubernetes, databases, Redis, object storage
- **External Integrations**: Source control (GitHub/GitLab), billing (Stripe), analytics

### Diagram: Overall System Architecture

```mermaid
graph TB
    subgraph "FrontendLayer"
        Dashboard["Dashboard React App"]
        Login["Authentication UI"]
        CreateWS["Workspace Creation UI"]
    end

    subgraph "APIGatewayLayer"
        GitpodServer["GitpodServerImpl (components/server/src/workspace/gitpod-server-impl.ts)"]
        PublicAPI["Public API Server"]
        WebSocket["WebSocket Manager"]
    end

    subgraph "CoreServices"
        WSManager["Workspace Manager"]
        WSStarter["Workspace Starter"]
        UserService["User Service"]
        ProjectService["Project Service"]
        AuthService["Authorization Service"]
    end

    subgraph "WorkspaceRuntime"
        WSDaemon["ws-daemon"]
        Supervisor["Supervisor"]
        IDEBackend["IDE Backend Plugins"]
    end

    subgraph "Infrastructure"
        K8s["Kubernetes Cluster"]
        Database["Database (PostgreSQL/MySQL)"]
        Redis["Redis"]
        Storage["Object Storage"]
    end

    subgraph "ExternalIntegrations"
        GitHub["GitHub/GitLab"]
        Stripe["Stripe"]
        Analytics["Analytics"]
    end

    Dashboard --> GitpodServer
    Dashboard --> PublicAPI
    Login --> GitpodServer
    CreateWS --> GitpodServer

    GitpodServer --> WSManager
    GitpodServer --> UserService
    GitpodServer --> ProjectService
    GitpodServer --> AuthService
    GitpodServer --> WebSocket

    WSManager --> WSStarter
    WSManager --> WSDaemon
    WSStarter --> K8s
    WSDaemon --> Supervisor
    Supervisor --> IDEBackend

    GitpodServer --> Database
    GitpodServer --> Redis
    WSManager --> K8s
    WSDaemon --> Storage

    GitpodServer --> GitHub
    GitpodServer --> Stripe
    Dashboard --> Analytics
```

Sources:
- [components/server/src/workspace/gitpod-server-impl.ts:156-201]()
- [components/server/src/workspace/workspace-starter.ts:225-253]()
- [components/gitpod-protocol/src/gitpod-service.ts:75-290]()
- [components/BUILD.yaml:1-130]()
- [.github/CODEOWNERS:1-131]()

## Key Code Entities and Their Roles

### Central Orchestrator: `GitpodServerImpl`

The main entry point for backend operations is the `GitpodServerImpl` class, which implements the `GitpodServer` interface. This class is responsible for:

- Handling all API requests from clients (dashboard, IDE, public API)
- Orchestrating workspace lifecycle (creation, start, stop, delete)
- Managing users, organizations, projects, and permissions
- Integrating with external services (source control, billing, analytics)
- Enforcing rate limiting and access control

#### Diagram: Main Backend API and Code Entities

```mermaid
classDiagram
    class "GitpodServer" {
        <<interface>>
        +getLoggedInUser()
        +createWorkspace()
        +startWorkspace()
        +stopWorkspace()
        +getWorkspaces()
        +deleteWorkspace()
        +updateLoggedInUser()
        +getAuthProviders()
        +getToken()
        +setWorkspaceDescription()
        +updateWorkspaceUserPin()
        +sendHeartBeat()
        +getWorkspaceTimeout()
        +setWorkspaceTimeout()
        +getWorkspaceEnvVars()
        +getAllEnvVars()
        +setEnvVar()
        +deleteEnvVar()
        +getSSHPublicKeys()
        +addSSHPublicKey()
        +deleteSSHPublicKey()
        +getTeam()
        +getTeams()
        +createTeam()
        +deleteTeam()
        +getOrgSettings()
        +updateOrgSettings()
        +getDefaultWorkspaceImage()
        +createProject()
        +deleteProject()
        +getTeamProjects()
        +findPrebuilds()
        +getPrebuild()
        +triggerPrebuild()
        +cancelPrebuild()
        +getGitpodTokens()
        +generateNewGitpodToken()
        +deleteGitpodToken()
        +trackEvent()
        +trackLocation()
        +identifyUser()
        +reportErrorBoundary()
        +getSupportedWorkspaceClasses()
        +updateWorkspaceTimeoutSetting()
        +getIDToken()
        +getOnboardingState()
    }
    class "GitpodServerImpl" {
        -workspaceDb: TracedWorkspaceDB
        -userDB: UserDB
        -workspaceService: WorkspaceService
        -userService: UserService
        -organizationService: OrganizationService
        -projectsService: ProjectsService
        -authorizationService: AuthorizationService
        -stripeService: StripeService
        -subscriber: RedisSubscriber
        -ideService: IDEService
        -prebuildManager: PrebuildManager
        -contextService: ContextService
        -analyticsController: AnalyticsController
        +getLoggedInUser()
        +createWorkspace()
        +startWorkspace()
        +stopWorkspace()
        +deleteWorkspace()
        +updateLoggedInUser()
        +getAuthProviders()
        +getToken()
        +setWorkspaceDescription()
        +updateWorkspaceUserPin()
        +sendHeartBeat()
        +getWorkspaceTimeout()
        +setWorkspaceTimeout()
        +getWorkspaceEnvVars()
        +getAllEnvVars()
        +setEnvVar()
        +deleteEnvVar()
        +getSSHPublicKeys()
        +addSSHPublicKey()
        +deleteSSHPublicKey()
        +getTeam()
        +getTeams()
        +createTeam()
        +deleteTeam()
        +getOrgSettings()
        +updateOrgSettings()
        +getDefaultWorkspaceImage()
        +createProject()
        +deleteProject()
        +getTeamProjects()
        +findPrebuilds()
        +getPrebuild()
        +triggerPrebuild()
        +cancelPrebuild()
        +getGitpodTokens()
        +generateNewGitpodToken()
        +deleteGitpodToken()
        +trackEvent()
        +trackLocation()
        +identifyUser()
        +reportErrorBoundary()
        +getSupportedWorkspaceClasses()
        +updateWorkspaceTimeoutSetting()
        +getIDToken()
        +getOnboardingState()
    }
    "GitpodServer" <|.. "GitpodServerImpl"
```

Sources:
- [components/server/src/workspace/gitpod-server-impl.ts:156-201]()
- [components/gitpod-protocol/src/gitpod-service.ts:75-290]()

### Workspace Lifecycle Management: `WorkspaceStarter` and Related Services

The `WorkspaceStarter` class is responsible for the initialization and startup of workspace instances. It coordinates:

- Image building and configuration
- Workspace instance creation and reconciliation
- Integration with Kubernetes and the workspace manager
- IDE configuration and environment variable resolution

#### Diagram: Workspace Lifecycle Sequence

```mermaid
sequenceDiagram
    participant "User (Dashboard)" as User
    participant "GitpodServerImpl" as Server
    participant "WorkspaceService"
    participant "WorkspaceStarter"
    participant "WorkspaceManager"
    participant "ws-daemon"
    participant "Supervisor"
    participant "IDE Backend"

    User->>Server: createWorkspace(options)
    Server->>WorkspaceService: createWorkspace()
    WorkspaceService->>WorkspaceStarter: startWorkspace()
    WorkspaceStarter->>WorkspaceManager: StartWorkspaceRequest
    WorkspaceManager->>ws-daemon: Pod scheduled to node
    ws-daemon->>Supervisor: Start supervisor process
    Supervisor->>IDE Backend: Launch IDE backend
    IDE Backend->>Supervisor: IDE ready signal
    Supervisor->>ws-daemon: Workspace ready
    ws-daemon->>WorkspaceManager: Update workspace status
    WorkspaceManager->>Server: Workspace running
    Server->>User: WorkspaceCreationResult
```

Sources:
- [components/server/src/workspace/workspace-starter.ts:225-394]()
- [components/server/src/workspace/gitpod-server-impl.ts:839-896]()
- [components/gitpod-protocol/src/gitpod-service.ts:129-130]()

### Data Models and Protocol

The Gitpod protocol defines the main data models and API interfaces. Key entities include:

| Entity                | Description                                      | Code Reference                                      |
|-----------------------|--------------------------------------------------|-----------------------------------------------------|
| `User`                | Represents a user                                | [components/gitpod-protocol/src/protocol.ts:17-64]()|
| `Workspace`           | A development environment                        | [components/gitpod-protocol/src/protocol.ts:708-772]()|
| `WorkspaceInstance`   | A running instance of a workspace                | [components/gitpod-protocol/src/protocol.ts:7-8, 615-621]()|
| `Organization`/`Team` | Groups of users                                  | [components/gitpod-protocol/src/teams-projects-protocol.ts]()|
| `Project`             | Configured Git repository for workspaces         | [components/gitpod-protocol/src/protocol.ts:9, 320-322]()|

Sources:
- [components/gitpod-protocol/src/protocol.ts:13-804]()
- [components/gitpod-protocol/src/gitpod-service.ts:63-500]()

## Workspace Lifecycle

A workspace in Gitpod transitions through several well-defined phases, each managed by specific code entities.

### Diagram: Workspace Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> "Creating": "GitpodServerImpl.createWorkspace()"
    "Creating" --> "Starting": "GitpodServerImpl.startWorkspace()"
    "Starting" --> "Preparing": "WorkspaceStarter.buildWorkspaceImage()"
    "Preparing" --> "Building": "WorkspaceStarter.createSpec()"
    "Building" --> "Running": "WorkspaceManager/Pod scheduled"
    "Running" --> "Stopping": "GitpodServerImpl.stopWorkspace()"
    "Stopping" --> "Stopped"
    "Stopped" --> [*]
    "Running" --> "Running": "sendHeartBeat()"
```

**Lifecycle Phases:**
1. **Creating**: Workspace is created from a repository context (`createWorkspace`)
2. **Starting**: Workspace instance is initialized (`startWorkspace`)
3. **Preparing/Building**: Container image is built or pulled
4. **Running**: Workspace is available for development
5. **Stopping/Stopped**: Workspace is stopped and resources are released

Sources:
- [components/server/src/workspace/gitpod-server-impl.ts:839-896]()
- [components/server/src/workspace/gitpod-server-impl.ts:570-610]()
- [components/server/src/workspace/workspace-starter.ts:255-394]()
- [components/ws-manager-api/core.proto:1-33]()

## Client Applications

### Dashboard (React)

The main user interface for Gitpod is implemented as a React application. It provides:

- Workspace management (creation, start, stop, delete)
- Organization and team management
- Billing and usage configuration
- Integration with the backend via the `GitpodService` API client

#### Diagram: Dashboard Application Structure and Data Flow

```mermaid
flowchart TB
    subgraph "DashboardReactApp"
        App["App Component"]
        RootRouter["RootAppRouter"]
        AppRoutes["AppRoutes"]
        StartWorkspace["StartWorkspace"]
        CreateWorkspace["CreateWorkspacePage"]
        TeamSettings["TeamSettingsPage"]
        UsageBilling["UsageBasedBillingConfig"]
        GitpodService["GitpodService (API Client)"]
        ReactQuery["React Query Hooks"]
    end

    App --> RootRouter
    RootRouter --> AppRoutes
    AppRoutes --> StartWorkspace
    AppRoutes --> CreateWorkspace
    AppRoutes --> TeamSettings
    TeamSettings --> UsageBilling

    StartWorkspace --> GitpodService
    CreateWorkspace --> GitpodService
    TeamSettings --> GitpodService
    UsageBilling --> GitpodService

    GitpodService --> ReactQuery
```

Sources:
- [components/dashboard/src/App.tsx:24-100]()
- [components/dashboard/src/start/StartWorkspace.tsx:41-103]()
- [components/dashboard/src/teams/TeamSettings.tsx:41-145]()
- [components/dashboard/src/components/UsageBasedBillingConfig.tsx:36-232]()

## Server Implementation and Rate Limiting

The backend server (`GitpodServerImpl`) uses dependency injection to compose its services. It exposes a large set of API methods, most of which are rate-limited to prevent abuse.

### Diagram: API Rate Limiting Flow

```mermaid
flowchart LR
    "ClientRequest" --> "UserRateLimiter (components/server/src/auth/rate-limiter.ts)"
    "UserRateLimiter" -- "Rate OK" --> "GitpodServerImpl"
    "UserRateLimiter" -- "Rate Exceeded" --> "RateLimiterError"
    "GitpodServerImpl" --> "ResponseToClient"
```

**Key rate limit groups:**

| Group             | Limit (per user/connection) | Duration      | Example Methods                |
|-------------------|----------------------------|---------------|-------------------------------|
| default           | 200                        | 60s           | getWorkspaces, getWorkspace   |
| getToken          | 500                        | 60s           | getToken                      |
| startWorkspace    | 3                          | 10s           | startWorkspace                |
| createWorkspace   | 3                          | 10s           | createWorkspace               |
| phoneVerification | 10                         | 10s           | sendPhoneNumberVerificationToken |

Sources:
- [components/server/src/workspace/gitpod-server-impl.ts:156-201]()
- [components/server/src/auth/rate-limiter.ts:29-284]()

## Workspace Infrastructure and Runtime

The workspace infrastructure is composed of several cooperating components, each with a clear code entity in the repository.

### Diagram: Workspace Infrastructure Code Entities

```mermaid
flowchart TB
    subgraph "WorkspaceManagement"
        WSManager["WorkspaceManager (ws-manager-mk2)"]
        WSStarter["WorkspaceStarter (components/server/src/workspace/workspace-starter.ts)"]
        WSProto["WorkspaceManager gRPC API (components/ws-manager-api/core.proto)"]
    end

    subgraph "WorkspaceInstance"
        Supervisor["Supervisor (components/supervisor)"]
        IDE["IDE Backend"]
        WSDaemon["ws-daemon (components/ws-daemon)"]
    end

    subgraph "ImageManagement"
        ImageBuilder["Image Builder (components/image-builder-mk3)"]
        RegistryFacade["Registry Facade (components/registry-facade)"]
    end

    WSProto --> WSManager
    WSManager --> WSStarter
    WSStarter --> WSDaemon
    WSDaemon --> Supervisor
    Supervisor --> IDE

    ImageBuilder --> WSManager
    RegistryFacade --> WSManager
```

Sources:
- [components/ws-manager-api/core.proto:11-31]()
- [components/server/src/workspace/workspace-starter.ts:225-394]()
- [components/ws-manager-api/typescript/src/core_pb.d.ts:18-35]()

## User, Organization, and Project Management

Gitpod supports a hierarchical model for ownership and access control, implemented in the following code entities:

- `UserService` (user management)
- `OrganizationService` (organization and team management)
- `ProjectsService` (project/repository management)

### Diagram: Ownership and Membership Model

```mermaid
flowchart TB
    "Organization (OrganizationService)" --> "Teams"
    "Organization (OrganizationService)" --> "Projects"
    "Teams" --> "Team Members"
    "Projects" --> "Workspaces"
    "Team Members" --> "Users"
    "Users" --> "Workspaces"
```

Users can belong to multiple organizations and teams. Workspaces are associated with projects, which are linked to organizations.

Sources:
- [components/server/src/user/user-service.ts:30-137]()
- [components/server/src/workspace/gitpod-server-impl.ts:174-175]()
- [components/dashboard/src/teams/TeamSettings.tsx:41-145]()
- [components/dashboard/src/teams/TeamUsageBasedBilling.tsx:14-35]()

<!-- Rate limiting is now covered in the "Server Implementation and Rate Limiting" section above. -->

## Conclusion

Gitpod is a comprehensive platform for cloud-based development environments, built on a microservice architecture. The system is composed of multiple components that handle different aspects of creating, configuring, and managing workspaces. The core server component, `GitpodServerImpl`, coordinates these components and provides a unified API for client applications.

Understanding the relationships between these components is key to working with the Gitpod codebase effectively.

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/dashboard/src/App.tsx](components/dashboard/src/App.tsx)
- [components/dashboard/src/app/AppRoutes.tsx](components/dashboard/src/app/AppRoutes.tsx)
- [components/dashboard/src/components/DateSelector.tsx](components/dashboard/src/components/DateSelector.tsx)
- [components/dashboard/src/components/LinkButton.tsx](components/dashboard/src/components/LinkButton.tsx)
- [components/dashboard/src/components/Loader.tsx](components/dashboard/src/components/Loader.tsx)
- [components/dashboard/src/components/PillLabel.tsx](components/dashboard/src/components/PillLabel.tsx)
- [components/dashboard/src/components/UsageBasedBillingConfig.tsx](components/dashboard/src/components/UsageBasedBillingConfig.tsx)
- [components/dashboard/src/icons/Spinner.svg](components/dashboard/src/icons/Spinner.svg)
- [components/dashboard/src/projects/projects.routes.ts](components/dashboard/src/projects/projects.routes.ts)
- [components/dashboard/src/teams/TeamSettings.tsx](components/dashboard/src/teams/TeamSettings.tsx)
- [components/dashboard/src/teams/TeamUsageBasedBilling.tsx](components/dashboard/src/teams/TeamUsageBasedBilling.tsx)
- [components/dashboard/src/workspaces/workspaces.routes.ts](components/dashboard/src/workspaces/workspaces.routes.ts)
- [components/gitpod-protocol/go/gitpod-service.go](components/gitpod-protocol/go/gitpod-service.go)
- [components/gitpod-protocol/go/mock.go](components/gitpod-protocol/go/mock.go)
- [components/gitpod-protocol/src/gitpod-service.ts](components/gitpod-protocol/src/gitpod-service.ts)
- [components/gitpod-protocol/src/protocol.ts](components/gitpod-protocol/src/protocol.ts)
- [components/server/src/auth/rate-limiter.ts](components/server/src/auth/rate-limiter.ts)
- [components/server/src/user/user-service.ts](components/server/src/user/user-service.ts)
- [components/server/src/workspace/config-provider.ts](components/server/src/workspace/config-provider.ts)
- [components/server/src/workspace/gitpod-server-impl.ts](components/server/src/workspace/gitpod-server-impl.ts)
- [components/server/src/workspace/image-source-provider.ts](components/server/src/workspace/image-source-provider.ts)
- [components/server/src/workspace/workspace-factory.ts](components/server/src/workspace/workspace-factory.ts)
- [components/server/src/workspace/workspace-starter.ts](components/server/src/workspace/workspace-starter.ts)
- [components/ws-manager-api/core.proto](components/ws-manager-api/core.proto)
- [components/ws-manager-api/go/core.pb.go](components/ws-manager-api/go/core.pb.go)
- [components/ws-manager-api/go/core_grpc.pb.go](components/ws-manager-api/go/core_grpc.pb.go)
- [components/ws-manager-api/go/mock/mock.go](components/ws-manager-api/go/mock/mock.go)
- [components/ws-manager-api/typescript/src/core_grpc_pb.d.ts](components/ws-manager-api/typescript/src/core_grpc_pb.d.ts)
- [components/ws-manager-api/typescript/src/core_grpc_pb.js](components/ws-manager-api/typescript/src/core_grpc_pb.js)
- [components/ws-manager-api/typescript/src/core_pb.d.ts](components/ws-manager-api/typescript/src/core_pb.d.ts)
- [components/ws-manager-api/typescript/src/core_pb.js](components/ws-manager-api/typescript/src/core_pb.js)
- [components/ws-manager-api/typescript/src/promisified-client.ts](components/ws-manager-api/typescript/src/promisified-client.ts)

</details>



This document provides a high-level overview of the Gitpod system architecture, focusing on the relationships and responsibilities of major components such as `GitpodServerImpl`, workspace management, and IDE integration. It is intended for developers, operators, and maintainers who need to understand how the main systems interact and where to find the relevant code entities.

For details on the modular structure and build/deployment organization, see [Component Structure](#1.2). For a step-by-step explanation of the workspace lifecycle, see [Workspace Management](#3).

---

## Purpose and Scope

This page covers:

- The main architectural layers and their responsibilities.
- The central role of `GitpodServerImpl` as the orchestrator.
- The flow of workspace creation, management, and IDE integration.
- Mapping of system concepts to code entities for easier navigation.

It does **not** cover:

- Detailed setup of the development environment ([Development Environment](#1.3)).
- Low-level implementation of individual services (see [Server-side Components](#2)).
- CI/CD and deployment specifics ([DevOps and Infrastructure](#5)).

---

## High-Level System Architecture

The Gitpod platform is organized into several logical layers, each responsible for a distinct set of concerns. The following diagram illustrates the main systems and their relationships, using code-accurate names where possible.

### Diagram: "Overall System Architecture (Code Entity Mapping)"

```mermaid
graph TB
    subgraph "Frontend Layer"
        Dashboard["Dashboard React App (components/dashboard/src/App.tsx)"]
        Login["Login UI (components/dashboard/src/Login.tsx)"]
        CreateWS["Workspace Creation UI (components/dashboard/src/workspaces/CreateWorkspacePage.tsx)"]
    end

    subgraph "API Gateway Layer"
        GitpodServerImpl["GitpodServerImpl (components/server/src/workspace/gitpod-server-impl.ts)"]
        PublicAPI["Public API Server"]
        WebSocketMgr["WebSocket Manager (components/server/src/websocket/websocket-connection-manager.ts)"]
    end

    subgraph "Core Services"
        WSManager["WorkspaceManager (gRPC, ws-manager-api)"]
        WSStarter["WorkspaceStarter (components/server/src/workspace/workspace-starter.ts)"]
        UserService["UserService (components/server/src/user/user-service.ts)"]
        ProjectService["ProjectsService (components/server/src/projects/projects-service.ts)"]
        AuthService["AuthorizationService (components/server/src/user/authorization-service.ts)"]
    end

    subgraph "Workspace Runtime"
        WSDaemon["ws-daemon"]
        Supervisor["Supervisor"]
        IDEBackend["IDE Backend Plugins"]
    end

    subgraph "Infrastructure"
        K8s["Kubernetes Cluster"]
        Database["DBWithTracing<WorkspaceDB> (components/server/src/workspace/gitpod-server-impl.ts)"]
        Redis["Redis (components/server/src/messaging/redis-subscriber.ts)"]
        Storage["Object Storage"]
    end

    subgraph "External Integrations"
        GitHub["GitHub/GitLab"]
        Stripe["Stripe"]
        Analytics["Analytics"]
    end

    Dashboard -->|JSON-RPC/gRPC| GitpodServerImpl
    Login --> GitpodServerImpl
    CreateWS --> GitpodServerImpl
    Dashboard --> PublicAPI
    GitpodServerImpl --> WSManager
    GitpodServerImpl --> UserService
    GitpodServerImpl --> ProjectService
    GitpodServerImpl --> AuthService
    GitpodServerImpl --> WebSocketMgr
    WSManager --> WSStarter
    WSManager --> WSDaemon
    WSStarter --> K8s
    WSDaemon --> Supervisor
    Supervisor --> IDEBackend
    GitpodServerImpl --> Database
    GitpodServerImpl --> Redis
    WSManager --> K8s
    WSDaemon --> Storage
    GitpodServerImpl --> GitHub
    GitpodServerImpl --> Stripe
    Dashboard --> Analytics
```

**Sources:**  
- [components/server/src/workspace/gitpod-server-impl.ts]()  
- [components/server/src/workspace/workspace-starter.ts]()  
- [components/server/src/user/user-service.ts]()  
- [components/dashboard/src/App.tsx]()  
- [components/gitpod-protocol/src/gitpod-service.ts]()  

---

## Central Orchestrator: `GitpodServerImpl`

At the heart of the system is the `GitpodServerImpl` class, which acts as the main API gateway and orchestrator for all backend operations. It exposes a JSON-RPC/gRPC API to the frontend and external clients, and coordinates the following:

- User authentication and session management.
- Workspace lifecycle (creation, start, stop, delete).
- Project and organization management.
- Integration with external services (e.g., GitHub, Stripe).
- Real-time updates via WebSocket.

### Key Code Entities

| System Concept         | Code Entity / File Path                                      |
|-----------------------|--------------------------------------------------------------|
| Main API Server       | `GitpodServerImpl` ([components/server/src/workspace/gitpod-server-impl.ts]()) |
| API Interface         | `GitpodServer` ([components/gitpod-protocol/src/gitpod-service.ts]())         |
| User Service          | `UserService` ([components/server/src/user/user-service.ts]())                |
| Workspace Service     | `WorkspaceService` ([components/server/src/workspace/workspace-service.ts]()) |
| Workspace Starter     | `WorkspaceStarter` ([components/server/src/workspace/workspace-starter.ts]()) |
| WebSocket Manager     | `WebSocketConnectionManager` ([components/server/src/websocket/websocket-connection-manager.ts]()) |

**Sources:**  
- [components/server/src/workspace/gitpod-server-impl.ts]()  
- [components/gitpod-protocol/src/gitpod-service.ts]()  

---

## Workspace Lifecycle: System Flow

Workspace management is a multi-stage process involving several components. The following sequence diagram shows the main flow for creating and starting a workspace, with code-accurate names.

### Diagram: "Workspace Lifecycle Sequence (Code Entities)"

```mermaid
sequenceDiagram
    participant "User (Dashboard)" as User
    participant "GitpodServerImpl" as Server
    participant "WorkspaceService" as WSService
    participant "WorkspaceStarter" as WSStarter
    participant "WorkspaceManager (gRPC)" as WSManager
    participant "ws-daemon" as Daemon
    participant "Supervisor" as Supervisor
    participant "IDE Backend" as IDE

    User->>Server: createWorkspace(options)
    Server->>WSService: createWorkspace(...)
    WSService->>WSStarter: startWorkspace(...)
    WSStarter->>WSManager: StartWorkspace gRPC
    WSManager->>Daemon: Pod scheduled to node
    Daemon->>Supervisor: Start supervisor process
    Supervisor->>IDE: Launch IDE backend
    IDE->>Supervisor: IDE ready signal
    Supervisor->>Daemon: Workspace ready
    Daemon->>WSManager: Update workspace status
    WSManager->>Server: Workspace running
    Server->>User: WorkspaceCreationResult
```

**Sources:**  
- [components/server/src/workspace/gitpod-server-impl.ts]()  
- [components/server/src/workspace/workspace-starter.ts]()  
- [components/gitpod-protocol/src/gitpod-service.ts]()  
- [components/ws-manager-api/core.proto]()  

---

## Data Flow and Authentication

Authentication and data access are handled through a combination of OAuth2 providers, session management, and permission checks. The `GitpodServerImpl` class enforces access control and delegates user and organization data management to specialized services.

### Diagram: "Authentication and Data Flow (Code Entities)"

```mermaid
graph TB
    subgraph "User Authentication"
        OAuth["OAuth2 Providers"]
        Auth["Authenticator"]
        Session["Session Handler"]
    end

    subgraph "Core Data Services"
        GitpodDB["DBWithTracing<WorkspaceDB>"]
        ProjectDB["ProjectDB"]
        UserDB["UserDB"]
        TeamDB["TeamDB"]
    end

    subgraph "Business Logic"
        GitpodServerImpl["GitpodServerImpl"]
        OrganizationService["OrganizationService"]
        ProjectsService["ProjectsService"]
        WorkspaceService["WorkspaceService"]
    end

    OAuth --> Auth
    Auth --> Session
    Session --> GitpodServerImpl
    GitpodServerImpl --> OrganizationService
    GitpodServerImpl --> ProjectsService
    GitpodServerImpl --> WorkspaceService
    OrganizationService --> TeamDB
    ProjectsService --> ProjectDB
    WorkspaceService --> GitpodDB
    OrganizationService --> UserDB
```

**Sources:**  
- [components/server/src/workspace/gitpod-server-impl.ts]()  
- [components/server/src/user/user-service.ts]()  
- [components/gitpod-protocol/src/protocol.ts]()  

---

## IDE Integration

Gitpod supports multiple IDEs (VS Code, JetBrains) through a modular integration system. The IDE to be used is determined during workspace startup, and the relevant backend plugin is launched inside the workspace container.

- IDE configuration is managed via Kubernetes ConfigMaps and workspace YAML files.
- The `IDEService` and related backend plugins handle IDE-specific logic.

**Sources:**  
- [components/server/src/workspace/gitpod-server-impl.ts]()  
- [components/server/src/ide-service.ts]()  
- [components/gitpod-protocol/src/protocol.ts]()  

---

## Summary Table: Key Architectural Components

| Layer                | Main Code Entities / Files                                              | Responsibilities                                  |
|----------------------|------------------------------------------------------------------------|---------------------------------------------------|
| Frontend             | `App.tsx`, `CreateWorkspacePage.tsx`                                   | User interface, workspace creation, dashboard     |
| API Gateway          | `GitpodServerImpl`, `GitpodServer`                                     | API endpoint, orchestration, access control       |
| Core Services        | `WorkspaceService`, `UserService`, `ProjectsService`, `AuthorizationService` | Business logic, data access, permissions          |
| Workspace Runtime    | `ws-daemon`, `Supervisor`, IDE plugins                                 | Workspace execution, IDE lifecycle                |
| Infrastructure       | `DBWithTracing<WorkspaceDB>`, `RedisSubscriber`, Kubernetes             | Persistence, caching, orchestration               |
| External Integrations| GitHub, Stripe, Analytics                                              | Source control, billing, analytics                |

**Sources:**  
- [components/server/src/workspace/gitpod-server-impl.ts]()  
- [components/server/src/workspace/workspace-starter.ts]()  
- [components/server/src/user/user-service.ts]()  
- [components/dashboard/src/App.tsx]()  

---

## Conclusion

This overview provides a map of the main systems, their code representations, and their interactions within the Gitpod architecture. For further details on specific components, see the linked pages in the documentation.

**Sources:**  
- [components/server/src/workspace/gitpod-server-impl.ts]()  
- [components/server/src/workspace/workspace-starter.ts]()  
- [components/server/src/user/user-service.ts]()  
- [components/gitpod-protocol/src/gitpod-service.ts]()  
- [components/dashboard/src/App.tsx]()  
- [components/gitpod-protocol/src/protocol.ts]()  
- [components/ws-manager-api/core.proto]()

---

# Page: Component Structure

# Component Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [components/BUILD.yaml](components/BUILD.yaml)
- [components/blobserve/go.mod](components/blobserve/go.mod)
- [components/blobserve/go.sum](components/blobserve/go.sum)
- [components/image-builder-bob/go.mod](components/image-builder-bob/go.mod)
- [components/image-builder-bob/go.sum](components/image-builder-bob/go.sum)
- [components/image-builder-mk3/go.mod](components/image-builder-mk3/go.mod)
- [components/image-builder-mk3/go.sum](components/image-builder-mk3/go.sum)
- [components/registry-facade/go.mod](components/registry-facade/go.mod)
- [components/registry-facade/go.sum](components/registry-facade/go.sum)
- [components/ws-daemon/go.mod](components/ws-daemon/go.mod)
- [components/ws-daemon/go.sum](components/ws-daemon/go.sum)
- [components/ws-daemon/seccomp-profile-installer/go.mod](components/ws-daemon/seccomp-profile-installer/go.mod)
- [gitpod-ws.code-workspace](gitpod-ws.code-workspace)
- [install/installer/go.mod](install/installer/go.mod)
- [install/installer/go.sum](install/installer/go.sum)
- [install/installer/pkg/components/components-webapp/components.go](install/installer/pkg/components/components-webapp/components.go)
- [install/installer/pkg/components/components-workspace/components.go](install/installer/pkg/components/components-workspace/components.go)
- [install/installer/pkg/components/ws-manager-mk2/tlssecret.go](install/installer/pkg/components/ws-manager-mk2/tlssecret.go)
- [install/installer/pkg/config/versions/versions.go](install/installer/pkg/config/versions/versions.go)

</details>



This document describes the modular component structure of the Gitpod system, including how components are organized, built, and deployed. It covers the build system architecture, component categorization, and dependency management patterns used throughout the codebase.

For information about individual component functionality, see the detailed sections on server-side components ([2](#2)), workspace management ([3](#3)), frontend components ([4](#4)), and infrastructure ([5](#5)).

## Component Organization Structure

Gitpod follows a microservices architecture where components are organized under the `/components/` directory. Each component is self-contained with its own build configuration, dependencies, and deployment artifacts.

```mermaid
graph TB
    subgraph "Repository Structure"
        Root["/"]
        Components["components/"]
        Install["install/"]
        Dev["dev/"]
        Test["test/"]
    end
    
    subgraph "Component Categories"
        Backend["Backend Services"]
        Frontend["Frontend Applications"] 
        Workspace["Workspace Runtime"]
        Infrastructure["Infrastructure"]
        APIs["API Definitions"]
    end
    
    subgraph "Build & Deploy"
        Leeway["Leeway Build System"]
        Installer["Installer System"]
        Docker["Docker Images"]
        Kubernetes["Kubernetes Manifests"]
    end
    
    Components --> Backend
    Components --> Frontend
    Components --> Workspace
    Components --> Infrastructure
    Components --> APIs
    
    Leeway --> Docker
    Installer --> Kubernetes
    Install --> Installer
```

**Component Directory Structure:**
The main components are organized as follows:

- **Server Components**: `server`, `public-api-server`, `proxy`, `registry-facade`
- **Workspace Runtime**: `supervisor`, `ws-daemon`, `ws-manager-mk2`, `workspacekit`
- **Frontend**: `dashboard`, `gitpod-protocol`
- **Infrastructure**: `image-builder-mk3`, `content-service`, `blobserve`
- **IDE Integration**: `ide/`, `ide-service`, `ide-proxy`, `ide-metrics`

Sources: [.github/CODEOWNERS:6-91](), [components/BUILD.yaml:32-90](), [gitpod-ws.code-workspace:7-127]()

## Build System Architecture

Gitpod uses **Leeway** as its primary build system, which provides workspace-aware building with strong dependency management and caching capabilities.

```mermaid
graph TB
    subgraph "Leeway Build System"
        BuildYAML["BUILD.yaml files"]
        LeewayCore["Leeway Engine"]
        PackageTypes["Package Types"]
    end
    
    subgraph "Package Types"
        Go["go packages"]
        Docker["docker packages"] 
        Yarn["yarn packages"]
        Generic["generic packages"]
    end
    
    subgraph "Build Outputs"
        Binaries["Go Binaries"]
        DockerImages["Docker Images"]
        NodeModules["Node Modules"]
        YarnApps["Yarn Applications"]
    end
    
    subgraph "Deployment Pipeline"
        AllDocker["all-docker target"]
        Installer["installer:docker"]
        Registry["Container Registry"]
    end
    
    BuildYAML --> LeewayCore
    LeewayCore --> PackageTypes
    
    Go --> Binaries
    Docker --> DockerImages
    Yarn --> NodeModules
    Yarn --> YarnApps
    
    DockerImages --> AllDocker
    AllDocker --> Installer
    Installer --> Registry
```

**Key Build Targets:**
The main build configuration defines several important targets:

- `all`: Complete build including Docker images and API publishing
- `all-docker`: Builds all Docker containers for deployment
- `needs-vuln-scan`: Subset of images requiring security scanning
- `publish-api`: Publishes TypeScript and protocol APIs

**Component Dependencies:**
Each component declares its dependencies through Leeway's package system. For example, the main build target orchestrates the entire system build:

Sources: [components/BUILD.yaml:6-17](), [components/BUILD.yaml:26-92](), [components/BUILD.yaml:126-137]()

## Component Categories

### Backend Services Components

```mermaid
graph LR
    subgraph "Core Backend Services"
        GitpodServer["server<br/>(GitpodServerImpl)"]
        PublicAPI["public-api-server<br/>(gRPC Gateway)"]
        Proxy["proxy<br/>(HTTP Router)"]
        Usage["usage<br/>(Billing Service)"]
    end
    
    subgraph "Data Services"
        ContentService["content-service<br/>(Git & Content)"]
        RegistryFacade["registry-facade<br/>(Container Registry)"]
        Blobserve["blobserve<br/>(Static Assets)"]
        GitpodDB["gitpod-db<br/>(Database Layer)"]
    end
    
    subgraph "Infrastructure Services"
        ImageBuilder["image-builder-mk3<br/>(Buildkit Integration)"]
        AgentSmith["agent-smith<br/>(Security Monitoring)"]
        ServiceWaiter["service-waiter<br/>(Health Checks)"]
        OpenvSX["openvsx-proxy<br/>(Extension Registry)"]
    end
    
    GitpodServer --> ContentService
    GitpodServer --> RegistryFacade
    GitpodServer --> GitpodDB
    PublicAPI --> GitpodServer
    Proxy --> GitpodServer
```

**Component Ownership Structure:**
Each component has designated team ownership as defined in the CODEOWNERS file. Most components are owned by `@gitpod-io/team-enterprise`, ensuring consistent maintenance and code review standards.

Sources: [.github/CODEOWNERS:6-91](), [components/BUILD.yaml:32-90]()

### Workspace Runtime Components

```mermaid
graph TB
    subgraph "Workspace Management"
        WSManagerMk2["ws-manager-mk2<br/>(Kubernetes Controller)"]
        WSManagerBridge["ws-manager-bridge<br/>(API Bridge)"]
        WSManagerAPI["ws-manager-api<br/>(gRPC Definitions)"]
    end
    
    subgraph "Node-Level Operations"
        WSDaemon["ws-daemon<br/>(Node Agent)"]
        WSDaemonAPI["ws-daemon-api<br/>(gRPC Definitions)"]
        SeccompInstaller["seccomp-profile-installer<br/>(Security Profiles)"]
    end
    
    subgraph "Workspace Runtime"
        Supervisor["supervisor<br/>(Process Manager)"]
        SupervisorAPI["supervisor-api<br/>(gRPC/TypeScript)"]
        Workspacekit["workspacekit<br/>(Workspace Tools)"]
    end
    
    subgraph "Networking & Proxy"
        WSProxy["ws-proxy<br/>(Ingress Controller)"]
        IDEProxy["ide-proxy<br/>(IDE Assets)"]
    end
    
    WSManagerMk2 --> WSDaemon
    WSDaemon --> Supervisor
    WSDaemon --> SeccompInstaller
    Supervisor --> Workspacekit
    WSProxy --> Supervisor
    IDEProxy --> Supervisor
```

**Go Module Dependencies:**
The workspace components maintain specific Go module dependencies. For example, `ws-daemon` includes container runtime dependencies:

Sources: [components/ws-daemon/go.mod:9-52](), [components/ws-daemon/seccomp-profile-installer/go.mod:9-12](), [gitpod-ws.code-workspace:63-76]()

### Frontend and Protocol Components

```mermaid
graph LR
    subgraph "Frontend Applications"
        Dashboard["dashboard<br/>(React App)"]
        LocalApp["local-app<br/>(Desktop Client)"]
    end
    
    subgraph "Protocol Definitions"
        GitpodProtocol["gitpod-protocol<br/>(TypeScript Interfaces)"]
        PublicAPITS["public-api/typescript<br/>(Generated Client)"]
    end
    
    subgraph "API Definitions"
        LocalAppAPI["local-app-api<br/>(gRPC + TypeScript)"]
        ContentServiceAPI["content-service-api<br/>(gRPC)"]
        UsageAPI["usage-api<br/>(gRPC)"]
    end
    
    Dashboard --> GitpodProtocol
    Dashboard --> PublicAPITS
    LocalApp --> LocalAppAPI
    LocalApp --> GitpodProtocol
```

Sources: [components/BUILD.yaml:128-137](), [gitpod-ws.code-workspace:25-90]()

## Deployment and Packaging Structure

### Container Image Build Pipeline

```mermaid
graph TB
    subgraph "Source Components"
        GoComponents["Go Components<br/>(server, ws-daemon, etc.)"]
        NodeComponents["Node Components<br/>(dashboard, protocol)"]
        IDEComponents["IDE Components<br/>(JetBrains, VS Code)"]
    end
    
    subgraph "Docker Build Process"
        LeewayDockerfile["leeway.Dockerfile"]
        ComponentDockers["Component Docker Builds"]
        AllDockerTarget["all-docker target"]
    end
    
    subgraph "Image Registry"
        VersionsImage["versions image<br/>(gitpod/versions)"]
        ComponentImages["Component Images"]
        VulnScanImages["Vuln Scan Subset"]
    end
    
    subgraph "Installer System"
        InstallerDocker["installer:docker"]
        VersionManifest["version-manifest"]
        K8sManifests["Kubernetes Manifests"]
    end
    
    GoComponents --> ComponentDockers
    NodeComponents --> ComponentDockers
    IDEComponents --> ComponentDockers
    
    ComponentDockers --> AllDockerTarget
    AllDockerTarget --> ComponentImages
    AllDockerTarget --> VersionsImage
    
    ComponentImages --> VulnScanImages
    VersionsImage --> InstallerDocker
    InstallerDocker --> K8sManifests
```

**Version Management:**
The build system generates a versions manifest that tracks all component versions for deployment consistency:

Sources: [components/BUILD.yaml:18-25](), [components/BUILD.yaml:92-98](), [dev/version-manifest:app]()

### Installer Component Structure

```mermaid
graph TB
    subgraph "Installer Package Structure"
        InstallerMain["installer/main.go"]
        ConfigVersions["config/versions"]
        ComponentInstallers["Component Installers"]
    end
    
    subgraph "Component Categories"
        WebappComponents["components-webapp<br/>(dashboard, content-service, etc.)"]
        WorkspaceComponents["components-workspace<br/>(ws-manager, ws-daemon, etc.)"]
        IDEComponents["components-ide<br/>(ide-service, ide-proxy)"]
    end
    
    subgraph "Installation Targets"
        K8sCluster["Kubernetes Cluster"]
        HelmCharts["Helm Charts"]
        ConfigMaps["ConfigMaps & Secrets"]
    end
    
    InstallerMain --> ConfigVersions
    ConfigVersions --> ComponentInstallers
    
    ComponentInstallers --> WebappComponents
    ComponentInstallers --> WorkspaceComponents
    ComponentInstallers --> IDEComponents
    
    WebappComponents --> K8sCluster
    WorkspaceComponents --> K8sCluster
    IDEComponents --> K8sCluster
```

**Installer Go Module Structure:**
The installer maintains dependencies on all major Gitpod components through local module replacements:

Sources: [install/installer/go.mod:14-31](), [install/installer/go.mod:331-379](), [install/installer/pkg/components/components-webapp/components.go:7-12](), [install/installer/pkg/components/components-workspace/components.go:7-12]()

## Dependency Management

### Go Module Architecture

```mermaid
graph TB
    subgraph "Common Dependencies"
        CommonGo["common-go<br/>(Shared utilities)"]
        ComponentsScrubber["components/scrubber<br/>(Data sanitization)"]
    end
    
    subgraph "API Dependencies"
        WSManagerAPI["ws-manager-api/go"]
        WSDaemonAPI["ws-daemon-api/go"]
        SupervisorAPI["supervisor-api/go"]
        ContentServiceAPI["content-service-api/go"]
    end
    
    subgraph "Service Dependencies"
        ContentService["content-service"]
        RegistryFacadeAPI["registry-facade-api/go"]
        UsageAPI["usage-api/go"]
    end
    
    subgraph "External Dependencies"
        K8sAPIs["k8s.io APIs<br/>(v0.31.9)"]
        ContainerdAPIs["containerd APIs"]
        GRPCAPIs["gRPC & Protocol Buffers"]
    end
    
    CommonGo --> K8sAPIs
    WSManagerAPI --> GRPCAPIs
    WSDaemonAPI --> ContainerdAPIs
    ContentService --> CommonGo
```

**Module Replacement Pattern:**
All components use local module replacements to ensure consistent versioning across the monorepo. For example, in `ws-daemon`:

```
replace github.com/gitpod-io/gitpod/common-go => ../common-go // leeway
replace github.com/gitpod-io/gitpod/content-service => ../content-service // leeway
```

**Kubernetes Version Management:**
All components are pinned to Kubernetes v0.31.9 through a consistent replacement pattern to ensure compatibility:

Sources: [components/ws-daemon/go.mod:206-276](), [components/image-builder-bob/go.mod:114-176](), [components/blobserve/go.mod:161-177](), [install/installer/go.mod:322-442]()

### Build Script Integration

**Code Generation Pipeline:**
The build system includes automated code generation for Protocol Buffer definitions:

```mermaid
graph LR
    subgraph "Protocol Generation"
        ProtoFiles["*.proto files"]
        GoGenerate["Go generation"]
        TSGenerate["TypeScript generation"]
    end
    
    subgraph "Components with Protobuf"
        LocalAppAPI["local-app-api"]
        SupervisorAPI["supervisor-api"] 
        WSDaemonAPI["ws-daemon-api"]
        WSManagerAPI["ws-manager-api"]
        ContentServiceAPI["content-service-api"]
    end
    
    ProtoFiles --> GoGenerate
    ProtoFiles --> TSGenerate
    
    GoGenerate --> LocalAppAPI
    GoGenerate --> SupervisorAPI
    TSGenerate --> SupervisorAPI
```

**Module Update Automation:**
The build system includes scripts for maintaining Go module dependencies across all components:

Sources: [components/BUILD.yaml:182-220](), [components/BUILD.yaml:185-193](), [components/BUILD.yaml:204-220]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.gitpod.yml](.gitpod.yml)
- [dev/image/Dockerfile](dev/image/Dockerfile)

</details>



This document covers the setup and configuration of the Gitpod development environment, including containerized development setup, tooling installation, and IDE integration. This focuses on the practical aspects of getting a development environment running using the `.gitpod.yml` configuration and associated Docker containers.

For information about the overall system architecture, see [Architecture Overview](#1.1). For details about the build system and component organization, see [Component Structure](#1.2). For CI/CD pipeline details, see [CI/CD Pipeline](#5.1).

## Container-Based Development Setup

The Gitpod development environment is built around a containerized approach using two primary methods: the main `.gitpod.yml` configuration and an alternative `.devcontainer` setup.

### Development Environment Structure

```mermaid
graph TB
    subgraph "Development Environment Entry Points"
        GitpodYml[".gitpod.yml<br/>Main Configuration"]
        DevContainer[".devcontainer/Dockerfile<br/>Alternative Setup"]
    end
    
    subgraph "Base Images"
        DevImage["eu.gcr.io/gitpod-core-dev/dev/dev-environment<br/>Custom Development Image"]
        WorkspaceBase["gitpod/workspace-gitpod-dev:latest<br/>Base Workspace Image"]
        UbuntuBase["ubuntu:jammy<br/>DevContainer Base"]
    end
    
    subgraph "Development Tools"
        Leeway["leeway<br/>Build System"]
        Kubectl["kubectl<br/>Kubernetes CLI"]
        Helm["helm<br/>Package Manager"]
        CloudTools["gcloud, aws, terraform<br/>Cloud CLIs"]
        DevCLIs["evans, yq, protoc<br/>Development CLIs"]
    end
    
    subgraph "Language Runtimes"
        NodeJS["Node.js v22.17.0<br/>JavaScript Runtime"]
        GoLang["Go 1.24.4<br/>Go Runtime"]
        JavaSDK["Java 11.0.27.fx-zulu<br/>Java Runtime"]
        Python["Python 3<br/>Python Runtime"]
    end
    
    subgraph "IDE Integration"
        VSCodeExt["VS Code Extensions<br/>EditorConfig, ESLint, etc."]
        JetBrainsConfig["JetBrains IntelliJ<br/>vmoptions: -Xmx4g"]
    end
    
    GitpodYml --> DevImage
    DevContainer --> UbuntuBase
    DevImage --> WorkspaceBase
    
    DevImage --> Leeway
    DevImage --> Kubectl
    DevImage --> Helm
    DevImage --> CloudTools
    DevImage --> DevCLIs
    
    DevImage --> NodeJS
    DevImage --> GoLang
    DevImage --> JavaSDK
    DevImage --> Python
    
    GitpodYml --> VSCodeExt
    GitpodYml --> JetBrainsConfig
```

The main development environment is configured through [.gitpod.yml:1-107](), which specifies the base image `eu.gcr.io/gitpod-core-dev/dev/dev-environment:main-gha.33389` and workspace settings including the checkout location at `gitpod` and workspace file `gitpod/gitpod-ws.code-workspace`.

**Sources:** [.gitpod.yml:1-3](), [dev/image/Dockerfile:5](), [.devcontainer/Dockerfile:1]()

### Initialization Task Flow

```mermaid
flowchart TD
    Start["Workspace Start"] --> GCPCleanup["Remove GCP_ADC_FILE<br/>Clean up Google Cloud credentials"]
    GCPCleanup --> GitpodCLI["Install gitpod CLI<br/>leeway run components/local-app:install-cli"]
    GitpodCLI --> GitHubAuth["Setup GitHub CLI Auth<br/>bash /workspace/gitpod/dev/setup-github-auth.sh"]
    GitHubAuth --> PreviewConfig["Preview environment configuration<br/>leeway run dev/preview:configure-workspace"]
    PreviewConfig --> InstallerDeps["Installer dependencies<br/>(cd install/installer && make deps)"]
    
    InstallerDeps --> ParallelBuilds["Parallel Build Tasks"]
    
    subgraph ParallelBuilds["Parallel Build Tasks"]
        JavaBuild["Java Gradle Build<br/>./gradlew build && buildPlugin"]
        TypeScriptBuild["TypeScript Build<br/>yarn && yarn build"]
        GoBuild["Go Build<br/>go mod verify"]
        PreCommit["Install pre-commit hooks<br/>pre-commit install --install-hooks"]
    end
    
    ParallelBuilds --> Ready["Development Environment Ready"]
```

The initialization process runs several tasks in sequence and parallel as defined in [.gitpod.yml:36-86](), including credential cleanup, CLI installation, and language-specific build processes.

**Sources:** [.gitpod.yml:37-86]()

## Development Tools and Dependencies

### Core Development Tools Installation

The development image includes an extensive set of tools installed through the custom Dockerfile. Key categories include:

| Tool Category | Tools | Installation Location |
|---------------|-------|---------------------|
| Kubernetes | `kubectl`, `helm`, `kubebuilder` | [dev/image/Dockerfile:24-34]() |
| Cloud CLIs | `gcloud`, `aws`, `terraform` | [dev/image/Dockerfile:136-186]() |
| Build Tools | `leeway`, `protoc`, `dazzle` | [dev/image/Dockerfile:47-85]() |
| Database | `cloud_sql_proxy`, `mysql-client` | [dev/image/Dockerfile:11-39]() |
| Monitoring | `evans`, `toxiproxy`, `promtool` | [dev/image/Dockerfile:56-208]() |

### Language Runtime Configuration

```mermaid
graph LR
    subgraph "Node.js Setup"
        NVMInstall["nvm install 22.17.0<br/>Node Version Manager"]
        NPMGlobals["npm install -g<br/>typescript, yarn, claude-code"]
        NodePath["PATH=/home/gitpod/.nvm/versions/node/v22.17.0/bin"]
    end
    
    subgraph "Java Setup"
        SDKMAN["SDKMAN Installation<br/>Java Version Manager"]
        JavaInstall["sdk install java 11.0.27.fx-zulu<br/>sdk install gradle, maven"]
        JavaEnv["GRADLE_USER_HOME=/workspace/.gradle/"]
    end
    
    subgraph "Go Setup"
        GoInstall["Go 1.24.4 Installation<br/>GOPATH=/root/go-packages"]
        GoTools["go install delve, golangci-lint<br/>Development Tools"]
        GoPath["PATH=$GOROOT/bin:$GOPATH/bin"]
    end
    
    NVMInstall --> NPMGlobals --> NodePath
    SDKMAN --> JavaInstall --> JavaEnv
    GoInstall --> GoTools --> GoPath
```

Language runtimes are configured with specific versions: Node.js `22.17.0` via nvm [dev/image/Dockerfile:126-131](), Java `11.0.27.fx-zulu` via SDKMAN [.devcontainer/Dockerfile:299-314](), and Go `1.24.4` [.devcontainer/Dockerfile:194-202]().

**Sources:** [dev/image/Dockerfile:126-131](), [.devcontainer/Dockerfile:194-202](), [.devcontainer/Dockerfile:299-314](), [.devcontainer/Dockerfile:329-338]()

### Leeway Build System Integration

The development environment is configured to work with the `leeway` build system through environment variables:

```bash
LEEWAY_WORKSPACE_ROOT=/workspace/gitpod
LEEWAY_REMOTE_CACHE_BUCKET=leeway-cache-dev-3ac8ef5
LEEWAY_CACHE_DIR=/workspace/.leeway/cache
LEEWAY_BUILD_DIR=/workspace/.leeway/build
```

The leeway binary is installed from GitHub releases at version `0.10.4` [dev/image/Dockerfile:48-54]() and configured with bash completion [dev/image/Dockerfile:134]().

**Sources:** [dev/image/Dockerfile:48-54](), [dev/image/Dockerfile:134](), [.devcontainer/Dockerfile:96-112]()

## IDE Configuration

### VS Code Extension Configuration

The workspace includes a curated set of VS Code extensions for development:

```mermaid
graph TB
    subgraph "Language Support"
        GoExt["golang.go<br/>Go Language Support"]
        KotlinExt["fwcd.kotlin<br/>Kotlin Support"]
        ESLintExt["dbaeumer.vscode-eslint<br/>JavaScript Linting"]
        PrettierExt["esbenp.prettier-vscode<br/>Code Formatting"]
    end
    
    subgraph "Infrastructure Tools"
        DockerExt["ms-azuretools.vscode-docker<br/>Docker Support"]
        K8sExt["ms-kubernetes-tools.vscode-kubernetes-tools<br/>Kubernetes Tools"]
        TerraformExt["hashicorp.terraform<br/>Terraform Support"]
        CaddyExt["matthewpi.caddyfile-support<br/>Caddy Configuration"]
    end
    
    subgraph "Development Tools"
        EditorConfigExt["EditorConfig.EditorConfig<br/>Editor Configuration"]
        Proto3Ext["zxh404.vscode-proto3<br/>Protocol Buffers"]
        JsonnetExt["heptio.jsonnet<br/>Jsonnet Support"]
        ShellCheckExt["timonwong.shellcheck<br/>Shell Script Linting"]
        MochaExt["hbenl.vscode-mocha-test-adapter<br/>Test Runner"]
        GitpodMonitorExt["akosyakov.gitpod-monitor<br/>Gitpod Monitoring"]
    end
```

These extensions are automatically installed as specified in [.gitpod.yml:88-103]().

**Sources:** [.gitpod.yml:88-103]()

### JetBrains IDE Configuration

JetBrains IDEs are configured with specific JVM options:

```yaml
jetbrains:
  intellij:
    vmoptions: -Xmx4g
```

This configuration allocates 4GB of heap memory to IntelliJ IDEA [.gitpod.yml:104-106]().

**Sources:** [.gitpod.yml:104-106]()

## Port Configuration and Service Access

The development environment exposes multiple ports for different services:

| Port | Service | Access Mode |
|------|---------|-------------|
| 1337 | Development Server | `open-preview` |
| 3000, 3001 | React Development | `ignore` |
| 3306 | MySQL Database | `ignore` |
| 5900, 6080 | VNC/noVNC | `ignore` |
| 7777 | Werft CI | `ignore` |
| 9229 | Node.js Debug | `ignore` |
| 9999 | Go Proxy | `ignore` |
| 13001 | Additional Service | `ignore` |
| 13444 | Dev Theia | Default |
| 8022 | SSH Port Forwarding | `ignore` |

Most ports are configured to `ignore` to prevent automatic opening, with only port 1337 set to `open-preview` for the main development server [.gitpod.yml:4-35]().

**Sources:** [.gitpod.yml:4-35]()

## Environment Variables and Configuration

### Development Environment Variables

```mermaid
graph TB
    subgraph "Build Configuration"
        LeewayVars["LEEWAY_WORKSPACE_ROOT<br/>LEEWAY_CACHE_DIR<br/>LEEWAY_BUILD_DIR"]
        GradleHome["GRADLE_USER_HOME=/workspace/.gradle/"]
        PreCommitHome["PRE_COMMIT_HOME=/workspace/.pre-commit"]
    end
    
    subgraph "Cloud Authentication"
        GCPAuth["PREVIEW_ENV_DEV_SA_KEY_PATH<br/>/home/gitpod/.config/gcloud/preview-environment-dev-sa.json"]
        GCPAllowExec["GOOGLE_EXTERNAL_ACCOUNT_ALLOW_EXECUTABLES=1"]
        WerftCred["WERFT_CREDENTIAL_HELPER<br/>WERFT_HOST<br/>WERFT_TLS_MODE"]
    end
    
    subgraph "Database Configuration"
        DBHost["DB_HOST=127.0.0.1"]
    end
    
    subgraph "Runtime Paths"
        NodePath["PATH includes Node.js, Yarn, PNPM"]
        GoPath["PATH includes Go binaries"]
        CloudPath["PATH includes Cloud CLIs"]
    end
```

Key environment variables are configured for build tools, cloud authentication, and runtime paths. The database host is set to localhost [dev/image/Dockerfile:164](), and various path extensions ensure development tools are accessible.

**Sources:** [dev/image/Dockerfile:49-53](), [dev/image/Dockerfile:164](), [dev/image/Dockerfile:250](), [.devcontainer/Dockerfile:354-360]()

### Google Cloud Configuration

The development environment includes pre-configured Google Cloud settings pointing to the `gitpod-dev` project through a default configuration file copied during image build [dev/image/Dockerfile:159-162]().

**Sources:** [dev/image/Dockerfile:159-162](), [dev/image/Dockerfile:136-149]()

---

# Page: Server-side Components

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

# Page: GitpodServerImpl and Core Services

# GitpodServerImpl and Core Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/dashboard/src/components/UsageBasedBillingConfig.tsx](components/dashboard/src/components/UsageBasedBillingConfig.tsx)
- [components/dashboard/src/teams/TeamUsageBasedBilling.tsx](components/dashboard/src/teams/TeamUsageBasedBilling.tsx)
- [components/gitpod-protocol/go/gitpod-service.go](components/gitpod-protocol/go/gitpod-service.go)
- [components/gitpod-protocol/go/mock.go](components/gitpod-protocol/go/mock.go)
- [components/gitpod-protocol/src/gitpod-service.ts](components/gitpod-protocol/src/gitpod-service.ts)
- [components/gitpod-protocol/src/protocol.ts](components/gitpod-protocol/src/protocol.ts)
- [components/server/src/auth/rate-limiter.ts](components/server/src/auth/rate-limiter.ts)
- [components/server/src/user/user-service.ts](components/server/src/user/user-service.ts)
- [components/server/src/workspace/config-provider.ts](components/server/src/workspace/config-provider.ts)
- [components/server/src/workspace/gitpod-server-impl.ts](components/server/src/workspace/gitpod-server-impl.ts)
- [components/server/src/workspace/image-source-provider.ts](components/server/src/workspace/image-source-provider.ts)
- [components/server/src/workspace/workspace-factory.ts](components/server/src/workspace/workspace-factory.ts)
- [components/server/src/workspace/workspace-starter.ts](components/server/src/workspace/workspace-starter.ts)

</details>



## Purpose and Scope

This document covers the `GitpodServerImpl` class and its supporting core services that form the backbone of the Gitpod server-side API. `GitpodServerImpl` serves as the central orchestrator for all major Gitpod operations including workspace management, user authentication, project handling, and external integrations.

For information about workspace lifecycle management at the infrastructure level, see [Workspace Management](#3). For details about dependency injection patterns, see [Dependency Injection and Container Module](#2.2). For organization and project-specific services, see [Organizations and Projects Management](#2.3).

## Architecture Overview

`GitpodServerImpl` implements the `GitpodServer` interface and acts as the primary JSON-RPC server endpoint that clients interact with. It coordinates between numerous specialized services through dependency injection.

### GitpodServerImpl as Central Hub

```mermaid
graph TB
    subgraph "Client Layer"
        Dashboard["Dashboard Frontend"]
        CLI["Gitpod CLI"]
        IDE["IDE Extensions"]
    end
    
    subgraph "API Layer"
        GitpodServerImpl["GitpodServerImpl<br/>(gitpod-server-impl.ts)"]
        WebSocket["WebSocket Connection<br/>Manager"]
        RateLimiter["Rate Limiter<br/>(rate-limiter.ts)"]
    end
    
    subgraph "Core Services"
        WorkspaceService["WorkspaceService"]
        UserService["UserService<br/>(user-service.ts)"]
        AuthService["AuthorizationService"]
        ProjectsService["ProjectsService"]
        OrganizationService["OrganizationService"]
        ContextService["ContextService"]
    end
    
    subgraph "Infrastructure Services"
        WorkspaceStarter["WorkspaceStarter<br/>(workspace-starter.ts)"]
        TokenProvider["TokenProvider"]
        AuthProviderService["AuthProviderService"]
        BillingService["StripeService"]
        ConfigProvider["ConfigProvider"]
    end
    
    Dashboard --> GitpodServerImpl
    CLI --> GitpodServerImpl
    IDE --> GitpodServerImpl
    
    GitpodServerImpl --> WebSocket
    GitpodServerImpl --> RateLimiter
    
    GitpodServerImpl --> WorkspaceService
    GitpodServerImpl --> UserService
    GitpodServerImpl --> AuthService
    GitpodServerImpl --> ProjectsService
    GitpodServerImpl --> OrganizationService
    GitpodServerImpl --> ContextService
    
    WorkspaceService --> WorkspaceStarter
    GitpodServerImpl --> TokenProvider
    GitpodServerImpl --> AuthProviderService
    GitpodServerImpl --> BillingService
    GitpodServerImpl --> ConfigProvider
```

Sources: [components/server/src/workspace/gitpod-server-impl.ts:156-201](), [components/gitpod-protocol/src/gitpod-service.ts:76-290]()

## Dependency Injection Architecture

The `GitpodServerImpl` constructor demonstrates extensive use of dependency injection with over 20 injected services. This pattern enables modularity and testability while maintaining clear separation of concerns.

### Key Injected Dependencies

| Service Category | Dependencies | Purpose |
|-----------------|-------------|---------|
| **Core Data** | `TracedWorkspaceDB`, `UserDB`, `TeamDB` | Database access layers |
| **Workspace** | `WorkspaceService`, `ContextParser`, `PrebuildManager` | Workspace lifecycle management |
| **Authentication** | `UserAuthentication`, `AuthorizationService`, `AuthProviderService` | User identity and permissions |
| **Billing** | `StripeService`, `BillingServiceClient`, `UsageService` | Payment and usage tracking |
| **Infrastructure** | `Config`, `RedisSubscriber`, `AnalyticsController` | System configuration and monitoring |

Sources: [components/server/src/workspace/gitpod-server-impl.ts:157-201]()

## API Method Categories

`GitpodServerImpl` implements the comprehensive `GitpodServer` interface, organizing functionality into logical categories:

### User Management Methods

```mermaid
graph LR
    UserMethods["User Management API"] --> getLoggedInUser["getLoggedInUser()"]
    UserMethods --> updateLoggedInUser["updateLoggedInUser()"]
    UserMethods --> deleteAccount["deleteAccount()"]
    UserMethods --> updateWorkspaceTimeoutSetting["updateWorkspaceTimeoutSetting()"]
    UserMethods --> getClientRegion["getClientRegion()"]
    
    getLoggedInUser --> checkUser["checkUser()"]
    updateLoggedInUser --> guardAccess["guardAccess()"]
    deleteAccount --> UserService["UserService.deleteUser()"]
```

Sources: [components/server/src/workspace/gitpod-server-impl.ts:414-526](), [components/gitpod-protocol/src/gitpod-service.ts:78-87]()

### Workspace Lifecycle Methods

The workspace management methods orchestrate the complete lifecycle from creation to deletion:

```mermaid
sequenceDiagram
    participant Client
    participant GitpodServerImpl
    participant WorkspaceService
    participant WorkspaceStarter
    participant Guard["Resource Access Guard"]
    
    Client->>GitpodServerImpl: createWorkspace(options)
    GitpodServerImpl->>GitpodServerImpl: checkAndBlockUser()
    GitpodServerImpl->>WorkspaceService: createWorkspace()
    GitpodServerImpl->>Guard: guardAccess(workspace, "create")
    GitpodServerImpl->>WorkspaceService: startWorkspace()
    WorkspaceService->>WorkspaceStarter: startWorkspace()
    GitpodServerImpl-->>Client: WorkspaceCreationResult
    
    Client->>GitpodServerImpl: stopWorkspace(workspaceId)
    GitpodServerImpl->>GitpodServerImpl: checkUser()
    GitpodServerImpl->>WorkspaceService: getWorkspace()
    GitpodServerImpl->>Guard: guardAccess(workspace, "get")
    GitpodServerImpl->>GitpodServerImpl: internalStopWorkspace()
```

Sources: [components/server/src/workspace/gitpod-server-impl.ts:838-896](), [components/server/src/workspace/gitpod-server-impl.ts:612-641]()

### Authentication and Authorization Flow

All API methods follow a consistent security pattern:

1. **User Verification**: `checkUser()` or `checkAndBlockUser()`
2. **Resource Access Control**: `guardAccess()` with resource-specific permissions
3. **Operation Execution**: Delegate to appropriate service
4. **Audit Logging**: Automatic logging with trace context

```mermaid
graph TD
    APICall["API Method Call"] --> checkUser["checkUser()<br/>Verify session & user state"]
    checkUser --> guardAccess["guardAccess()<br/>Check resource permissions"]
    guardAccess --> executeOperation["Execute Business Logic<br/>via injected services"]
    executeOperation --> auditLog["Audit Logging<br/>with TraceContext"]
    
    checkUser --> UserBlocked{User Blocked?}
    UserBlocked -->|Yes| ErrorUserBlocked["ApplicationError<br/>USER_BLOCKED"]
    UserBlocked -->|No| guardAccess
    
    guardAccess --> HasPermission{Has Permission?}
    HasPermission -->|No| ErrorPermissionDenied["ApplicationError<br/>PERMISSION_DENIED"]
    HasPermission -->|Yes| executeOperation
```

Sources: [components/server/src/workspace/gitpod-server-impl.ts:367-412](), [components/server/src/workspace/gitpod-server-impl.ts:334-341]()

## Real-time Communication and Events

`GitpodServerImpl` manages bidirectional communication with clients through WebSocket connections and event subscriptions.

### Event Subscription System

```mermaid
graph TB
    subgraph "Initialization"
        initialize["initialize()<br/>Set up client connection"]
        listenWorkspace["listenForWorkspaceInstanceUpdates()"]
        listenPrebuild["listenForPrebuildUpdates()"]
    end
    
    subgraph "Event Sources"
        RedisSubscriber["RedisSubscriber"]
        WorkspaceEvents["Workspace Instance Updates"]
        PrebuildEvents["Prebuild Status Updates"]
    end
    
    subgraph "Client Delivery"
        forwardInstanceUpdate["forwardInstanceUpdateToClient()"]
        onInstanceUpdate["client.onInstanceUpdate()"]
        onPrebuildUpdate["client.onPrebuildUpdate()"]
    end
    
    initialize --> listenWorkspace
    initialize --> listenPrebuild
    
    RedisSubscriber --> WorkspaceEvents
    RedisSubscriber --> PrebuildEvents
    
    WorkspaceEvents --> forwardInstanceUpdate
    PrebuildEvents --> onPrebuildUpdate
    
    forwardInstanceUpdate --> onInstanceUpdate
```

Sources: [components/server/src/workspace/gitpod-server-impl.ts:218-242](), [components/server/src/workspace/gitpod-server-impl.ts:293-328]()

## Rate Limiting and Protection

The system implements comprehensive rate limiting to protect against abuse and ensure fair resource usage.

### Rate Limiting Configuration

| Method Group | Points | Duration | Purpose |
|-------------|--------|----------|---------|
| `default` | 200 | 60s | General API calls |
| `startWorkspace` | 3 | 10s | Workspace creation throttling |
| `createWorkspace` | 3 | 10s | Workspace creation throttling |
| `phoneVerification` | 10 | 10s | Phone verification attempts |
| `sendHeartBeat` | 100 | 300s | Workspace heartbeat signals |

Sources: [components/server/src/auth/rate-limiter.ts:17-33](), [components/server/src/auth/rate-limiter.ts:205-230]()

## Error Handling and Monitoring

`GitpodServerImpl` implements comprehensive error handling with structured logging and tracing.

### Error Patterns

```mermaid
graph LR
    subgraph "Error Types"
        ApplicationError["ApplicationError<br/>with ErrorCodes"]
        ValidationError["Validation Errors<br/>(e.g., InvalidGitpodYMLError)"]
        InfrastructureError["Infrastructure Errors<br/>(e.g., cluster maintenance)"]
    end
    
    subgraph "Error Handling"
        logAndTrace["logAndTraceStartWorkspaceError()"]
        censorSensitive["censorInstance()<br/>Remove sensitive data"]
        structuredLogging["Structured Logging<br/>with TraceContext"]
    end
    
    subgraph "Response"
        ClientError["Error Response to Client"]
        Metrics["Prometheus Metrics<br/>increaseFailedInstanceStartCounter"]
    end
    
    ApplicationError --> logAndTrace
    ValidationError --> logAndTrace
    InfrastructureError --> logAndTrace
    
    logAndTrace --> censorSensitive
    logAndTrace --> structuredLogging
    
    structuredLogging --> ClientError
    structuredLogging --> Metrics
```

Sources: [components/server/src/workspace/gitpod-server-impl.ts:349-365](), [components/server/src/workspace/gitpod-server-impl.ts:389-391]()

## Integration Points

`GitpodServerImpl` serves as the integration hub for external services and internal components:

- **Billing Integration**: Stripe service for payment processing and usage tracking
- **Analytics**: Event tracking and user identification for business intelligence
- **Authentication Providers**: OAuth integration with GitHub, GitLab, and other providers
- **IDE Services**: Configuration and lifecycle management for VS Code and JetBrains IDEs
- **Workspace Infrastructure**: Interface with workspace managers and Kubernetes clusters

Sources: [components/server/src/workspace/gitpod-server-impl.ts:117-141](), [components/gitpod-protocol/src/gitpod-service.ts:245-290]()

---

# Page: Dependency Injection and Container Module

# Dependency Injection and Container Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/dashboard/src/user-context.tsx](components/dashboard/src/user-context.tsx)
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
- [components/server/src/util/featureflags.ts](components/server/src/util/featureflags.ts)
- [components/server/src/util/log-context.ts](components/server/src/util/log-context.ts)
- [components/server/src/websocket/websocket-connection-manager.ts](components/server/src/websocket/websocket-connection-manager.ts)

</details>



This page documents the dependency injection (DI) system used in Gitpod's server components. It explains how the InversifyJS container is configured, how services are registered, and how the dependency graph is constructed at runtime.

For information about the server's overall architecture, see [Architecture Overview](#1.1). For details about specific server-side components that are wired together using this DI system, see [GitpodServerImpl and Core Services](#2.1).

## Overview of Dependency Injection in Gitpod

Gitpod's server uses InversifyJS, a powerful dependency injection framework for TypeScript applications. The container module defines how services are registered, instantiated, and connected to each other, forming the backbone of the server's architecture.

The main container module is defined in `container-module.ts` and is responsible for:

1. Registering all server components with their appropriate lifecycle scopes
2. Configuring external service clients (gRPC, Redis, etc.)
3. Setting up authentication and authorization services
4. Wiring together the core server functionality

Sources: [components/server/src/container-module.ts:1-435]()

## Container Module Structure

The container module is implemented as an InversifyJS `ContainerModule` that registers all services through a binding function. This function receives various methods to bind, unbind, and configure services.

```mermaid
graph TD
    subgraph "Container Module"
        CM["productionContainerModule"]
        BF["Binding Function"]
    end
    
    subgraph "Service Registration"
        SR1["Singleton Services"]
        SR2["Factory Services"]
        SR3["Dynamic Value Services"]
    end
    
    subgraph "External Clients"
        EC1["gRPC Clients"]
        EC2["Redis Client"]
        EC3["Content Service"]
    end
    
    CM --> BF
    BF --> SR1
    BF --> SR2
    BF --> SR3
    BF --> EC1
    BF --> EC2
    BF --> EC3
```

The `productionContainerModule` is the main container module that registers all services for the production environment. It uses different binding strategies depending on the service's lifecycle requirements.

Sources: [components/server/src/container-module.ts:143-434]()

## Key Binding Strategies

The container module uses several binding strategies to register services:

1. **Singleton Binding**: Most services are registered as singletons using `.inSingletonScope()`, ensuring only one instance exists throughout the application lifecycle.

2. **Factory Binding**: Some services are registered as factories, allowing them to be created on demand with specific parameters.

3. **Dynamic Value Binding**: Services that require runtime configuration or complex initialization are bound using `.toDynamicValue()`.

4. **Auto Factory Binding**: For services that need to be created automatically, `.toAutoFactory()` is used.

```mermaid
graph LR
    subgraph "Binding Types"
        B1["bind(Interface)"]
        
        S1["toSelf()"]
        S2["toService()"]
        S3["toDynamicValue()"]
        S4["toFactory()"]
        S5["toAutoFactory()"]
        
        L1["inSingletonScope()"]
        L2["inTransientScope()"]
        L3["inRequestScope()"]
    end
    
    B1 --> S1
    B1 --> S2
    B1 --> S3
    B1 --> S4
    B1 --> S5
    
    S1 --> L1
    S1 --> L2
    S1 --> L3
    
    S3 --> L1
```

Sources: [components/server/src/container-module.ts:146-149](), [components/server/src/container-module.ts:182-183](), [components/server/src/container-module.ts:190-203]()

## Core Service Registration

The container module registers all core services that make up the Gitpod server. Here's a breakdown of the main service categories:

### Authentication and Authorization Services

```mermaid
graph TD
    subgraph "Authentication Services"
        Auth["Authenticator"]
        UserAuth["UserAuthentication"]
        BearerAuth["BearerAuth"]
        AuthJWT["AuthJWT"]
        SignInJWT["SignInJWT"]
        NonceService["NonceService"]
        SessionHandler["SessionHandler"]
    end
    
    subgraph "Authorization Services"
        Authorizer["Authorizer"]
        RelationshipUpdater["RelationshipUpdater"]
        SpiceDBClient["SpiceDBClientProvider"]
        AuthorizationService["AuthorizationService"]
    end
    
    Auth --> UserAuth
    Auth --> BearerAuth
    Auth --> AuthJWT
    Auth --> SignInJWT
    Auth --> NonceService
    Auth --> SessionHandler
    
    Authorizer --> SpiceDBClient
    Authorizer --> RelationshipUpdater
    AuthorizationService --> Authorizer
```

Sources: [components/server/src/container-module.ts:163-164](), [components/server/src/container-module.ts:255-256](), [components/server/src/container-module.ts:368-370](), [components/server/src/container-module.ts:343-363]()

### Workspace and Project Services

```mermaid
graph TD
    subgraph "Workspace Services"
        WS["WorkspaceService"]
        WSF["WorkspaceFactory"]
        WSS["WorkspaceStarter"]
        WSSC["WorkspaceStartController"]
        ISP["ImageSourceProvider"]
        GSIMPL["GitpodServerImpl"]
    end
    
    subgraph "Project Services"
        PS["ProjectsService"]
        PBM["PrebuildManager"]
        LPBM["LazyPrebuildManager"]
        IWS["IncrementalWorkspaceService"]
    end
    
    WS --> WSF
    WS --> WSS
    WSS --> WSSC
    WSS --> ISP
    GSIMPL --> WS
    
    PS --> PBM
    PS --> LPBM
    PS --> IWS
```

Sources: [components/server/src/container-module.ts:175-180](), [components/server/src/container-module.ts:189](), [components/server/src/container-module.ts:293-294](), [components/server/src/container-module.ts:372-386]()

### External Service Clients

The container module also configures clients for external services:

```mermaid
graph TD
    subgraph "External Service Clients"
        WMC["WorkspaceManagerClientProvider"]
        WMCS["WorkspaceManagerClientProviderCompositeSource"]
        IBCP["ImageBuilderClientProvider"]
        WCIBCP["WorkspaceClusterImagebuilderClientProvider"]
        USAGEC["UsageServiceClient"]
        BILLINGC["BillingServiceClient"]
        IDEC["IDEServiceClient"]
        REDIS["Redis"]
        REDISM["RedisMutex"]
        REDISS["RedisSubscriber"]
        REDISP["RedisPublisher"]
    end
    
    WMC --> WMCS
    IBCP --> WCIBCP
    
    subgraph "gRPC Clients"
        USAGEC
        BILLINGC
        IDEC
    end
    
    subgraph "Redis Clients"
        REDIS
        REDISM
        REDISS
        REDISP
    end
```

Sources: [components/server/src/container-module.ts:240-244](), [components/server/src/container-module.ts:211-213](), [components/server/src/container-module.ts:298-329](), [components/server/src/container-module.ts:409-419]()

## Server Initialization Flow

When the server starts, the container module is used to create and initialize all services. The following diagram shows the initialization flow:

```mermaid
sequenceDiagram
    participant Server
    participant Container
    participant SessionHandler
    participant Authenticator
    participant WebsocketConnectionManager
    participant GitpodServerImpl
    
    Server->>Container: Create container with productionContainerModule
    Container->>Server: Return initialized container
    Server->>Server: init(app)
    Server->>SessionHandler: http()
    SessionHandler->>Server: Return session middleware
    Server->>Authenticator: init(app)
    Authenticator->>Server: Initialize passport and auth routes
    Server->>Server: registerRoutes(app)
    Server->>WebsocketConnectionManager: Configure WebSocket handlers
    WebsocketConnectionManager->>GitpodServerImpl: Create server instances for connections
    Server->>Server: start(port)
```

Sources: [components/server/src/server.ts:109-305]()

## WebSocket Connection Management

The WebSocket connection manager is a critical component that uses the dependency injection system to create GitpodServerImpl instances for each client connection:

```mermaid
graph TD
    subgraph "WebSocket Connection Flow"
        WCM["WebsocketConnectionManager"]
        JSONRPC["GitpodJsonRpcConnectionHandler"]
        FACTORY["ServerFactory"]
        GSIMPL["GitpodServerImpl"]
        CLIENT["Client Connection"]
        CONTEXT["WebsocketClientContext"]
    end
    
    CLIENT --> WCM
    WCM --> JSONRPC
    JSONRPC --> FACTORY
    FACTORY --> GSIMPL
    WCM --> CONTEXT
    CONTEXT --> GSIMPL
```

The `WebsocketConnectionManager` uses a factory function to create new `GitpodServerImpl` instances for each client connection. It also manages client contexts and resource access guards.

Sources: [components/server/src/websocket/websocket-connection-manager.ts:193-325](), [components/server/src/container-module.ts:182-183](), [components/server/src/container-module.ts:190-203]()

## Authentication and Session Management

The session handler and authentication services are wired together through the container module:

```mermaid
graph TD
    subgraph "Authentication Flow"
        SH["SessionHandler"]
        AUTH["Authenticator"]
        AJWT["AuthJWT"]
        SJWT["SignInJWT"]
        LCH["LoginCompletionHandler"]
        US["UserService"]
    end
    
    SH --> AJWT
    SH --> US
    
    AUTH --> SJWT
    AUTH --> LCH
    
    LCH --> SH
    LCH --> US
```

The `SessionHandler` is responsible for verifying JWT tokens and creating session cookies. The `Authenticator` handles the OAuth flow and user authentication.

Sources: [components/server/src/session-handler.ts:22-290](), [components/server/src/auth/authenticator.ts:26-370](), [components/server/src/auth/login-completion-handler.ts:24-121]()

## Metrics and Monitoring

The container module also registers services for metrics collection and monitoring:

```mermaid
graph TD
    subgraph "Metrics and Monitoring"
        PCM["PrometheusClientCallMetrics"]
        ICM["IClientCallMetrics"]
        ME["MonitoringEndpointsApp"]
        PA["ProbesApp"]
        LC["LivenessController"]
        SC["StartupController"]
        RC["ReadinessController"]
    end
    
    PCM --> ICM
    ME --> PCM
    PA --> LC
    PA --> SC
    PA --> RC
```

Sources: [components/server/src/container-module.ts:205-209](), [components/server/src/container-module.ts:229](), [components/server/src/container-module.ts:248-251]()

## Periodic Jobs and Background Tasks

The container module registers various background jobs that run periodically:

```mermaid
graph TD
    subgraph "Background Jobs"
        JR["JobRunner"]
        WGC["WorkspaceGarbageCollector"]
        TGC["TokenGarbageCollector"]
        WHGC["WebhookEventGarbageCollector"]
        DGC["DatabaseGarbageCollector"]
        OTSGC["OTSGarbageCollector"]
        SJ["SnapshotsJob"]
        RUJ["RelationshipUpdateJob"]
        IAC["InstallationAdminCleanup"]
        ALGC["AuditLogGarbageCollectorJob"]
    end
    
    JR --> WGC
    JR --> TGC
    JR --> WHGC
    JR --> DGC
    JR --> OTSGC
    JR --> SJ
    JR --> RUJ
    JR --> IAC
    JR --> ALGC
```

Sources: [components/server/src/container-module.ts:396-406]()

## Lazy Loading and Circular Dependencies

The container module uses factory functions to handle circular dependencies:

```mermaid
graph TD
    subgraph "Lazy Loading Pattern"
        LOS["LazyOrganizationService"]
        OS["OrganizationService"]
        LPBM["LazyPrebuildManager"]
        PBM["PrebuildManager"]
        DWIV["DefaultWorkspaceImageValidator"]
        WS["WorkspaceService"]
    end
    
    LOS -->|"factory()"| OS
    LPBM -->|"factory()"| PBM
    DWIV -->|"async function"| WS
```

This pattern is used to break circular dependencies by providing a factory function that returns the actual service when needed.

Sources: [components/server/src/container-module.ts:287-292](), [components/server/src/container-module.ts:373-378](), [components/server/src/container-module.ts:421-429]()

## Request Context and Tracing

The container module integrates with the tracing system to provide request context and distributed tracing:

```mermaid
graph TD
    subgraph "Tracing System"
        TC["TraceContext"]
        PCM["PrometheusClientCallMetrics"]
        ICM["IClientCallMetrics"]
        RC["RequestContext"]
    end
    
    TC --> PCM
    PCM --> ICM
    RC --> TC
```

Sources: [components/server/src/container-module.ts:205-209](), [components/gitpod-protocol/src/util/tracing.ts:14-296](), [components/server/src/util/log-context.ts:7-44]()

## Conclusion

The dependency injection system in Gitpod's server is a critical component that enables modular, testable, and maintainable code. By using InversifyJS and the container module pattern, Gitpod achieves a clean separation of concerns and a well-structured dependency graph.

Understanding how services are registered and wired together in the container module is essential for working with the Gitpod server codebase, as it forms the foundation for all server-side functionality.

---

# Page: Organizations and Projects Management

# Organizations and Projects Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/dashboard/src/data/organizations/update-org-settings-mutation.ts](components/dashboard/src/data/organizations/update-org-settings-mutation.ts)
- [components/dashboard/src/service/json-rpc-organization-client.ts](components/dashboard/src/service/json-rpc-organization-client.ts)
- [components/gitpod-db/src/project-db.spec.db.ts](components/gitpod-db/src/project-db.spec.db.ts)
- [components/gitpod-db/src/project-db.ts](components/gitpod-db/src/project-db.ts)
- [components/gitpod-db/src/team-db.spec.db.ts](components/gitpod-db/src/team-db.spec.db.ts)
- [components/gitpod-db/src/team-db.ts](components/gitpod-db/src/team-db.ts)
- [components/gitpod-db/src/typeorm/entity/db-project.ts](components/gitpod-db/src/typeorm/entity/db-project.ts)
- [components/gitpod-db/src/typeorm/entity/db-team-settings.ts](components/gitpod-db/src/typeorm/entity/db-team-settings.ts)
- [components/gitpod-db/src/typeorm/project-db-impl.ts](components/gitpod-db/src/typeorm/project-db-impl.ts)
- [components/gitpod-db/src/typeorm/team-db-impl.ts](components/gitpod-db/src/typeorm/team-db-impl.ts)
- [components/gitpod-db/src/typeorm/user-db-impl.ts](components/gitpod-db/src/typeorm/user-db-impl.ts)
- [components/gitpod-db/src/user-db.spec.db.ts](components/gitpod-db/src/user-db.spec.db.ts)
- [components/gitpod-db/src/user-db.ts](components/gitpod-db/src/user-db.ts)
- [components/gitpod-protocol/src/teams-projects-protocol.ts](components/gitpod-protocol/src/teams-projects-protocol.ts)
- [components/public-api/gitpod/v1/organization.proto](components/public-api/gitpod/v1/organization.proto)
- [components/public-api/go/v1/organization.pb.go](components/public-api/go/v1/organization.pb.go)
- [components/public-api/java/src/main/java/io/gitpod/publicapi/v1/OrganizationOuterClass.java](components/public-api/java/src/main/java/io/gitpod/publicapi/v1/OrganizationOuterClass.java)
- [components/public-api/typescript-common/src/public-api-converter.ts](components/public-api/typescript-common/src/public-api-converter.ts)
- [components/public-api/typescript/src/gitpod/v1/organization_pb.ts](components/public-api/typescript/src/gitpod/v1/organization_pb.ts)
- [components/server/src/api/organization-service-api.ts](components/server/src/api/organization-service-api.ts)
- [components/server/src/orgs/organization-service.spec.db.ts](components/server/src/orgs/organization-service.spec.db.ts)
- [components/server/src/orgs/organization-service.ts](components/server/src/orgs/organization-service.ts)
- [components/server/src/orgs/usage-service.spec.db.ts](components/server/src/orgs/usage-service.spec.db.ts)
- [components/server/src/projects/projects-service.spec.db.ts](components/server/src/projects/projects-service.spec.db.ts)
- [components/server/src/projects/projects-service.ts](components/server/src/projects/projects-service.ts)
- [components/server/src/user/user-service.spec.db.ts](components/server/src/user/user-service.spec.db.ts)

</details>



This document describes the core systems and components that manage organizations (teams) and projects within Gitpod. It covers the data models, services, and APIs that enable users to create and manage organizations, add members with different roles, and configure projects within those organizations.

For information about workspace management, see [Workspace Management](#3).

## Overview

Gitpod's organization and project management system provides a hierarchical structure where:

1. **Organizations** (also called teams) are collections of users with different roles (owner, member, collaborator)
2. **Projects** are repositories configured within organizations with specific settings
3. **Environment Variables** can be defined at both organization and project levels

```mermaid
graph TD
    subgraph "Organization Structure"
        Organization["Organization (Team)"]
        Member["Organization Member"]
        Project["Project"]
        EnvVar["Environment Variables"]
        Settings["Organization Settings"]
        
        Organization -->|"has many"| Member
        Organization -->|"has many"| Project
        Organization -->|"has"| Settings
        Organization -->|"has many"| EnvVar
        Project -->|"has many"| EnvVar
    end
```

Sources:
- [components/gitpod-protocol/src/teams-projects-protocol.ts:212-222](components/gitpod-protocol/src/teams-projects-protocol.ts:212-222)
- [components/gitpod-db/src/team-db.ts:6-66](components/gitpod-db/src/team-db.ts:6-66)
- [components/gitpod-db/src/project-db.ts:6-46](components/gitpod-db/src/project-db.ts:6-46)

## Core Data Models

### Organization (Team)

Organizations (also referred to as "teams" in some parts of the codebase) represent a group of users who collaborate together. The `Organization` interface defines the structure:

```mermaid
classDiagram
    class Organization {
        id: string
        name: string
        slug?: string
        creationTime: string
        markedDeleted?: boolean
        maintenanceMode?: boolean
        maintenanceNotification?: MaintenanceNotification
    }
    
    class MaintenanceNotification {
        enabled: boolean
        message?: string
    }
    
    Organization --> MaintenanceNotification
```

Sources:
- [components/gitpod-protocol/src/teams-projects-protocol.ts:212-226](components/gitpod-protocol/src/teams-projects-protocol.ts:212-226)
- [components/gitpod-db/src/typeorm/entity/db-team-settings.ts:1-60](components/gitpod-db/src/typeorm/entity/db-team-settings.ts:1-60)

### Organization Settings

Organizations have configurable settings that control workspace behavior, permissions, and more:

```mermaid
classDiagram
    class OrganizationSettings {
        workspaceSharingDisabled?: boolean
        defaultWorkspaceImage?: string
        allowedWorkspaceClasses?: string[]
        pinnedEditorVersions?: { [key: string]: string }
        restrictedEditorNames?: string[]
        defaultRole?: OrgMemberRole
        timeoutSettings?: TimeoutSettings
        roleRestrictions?: RoleRestrictions
        maxParallelRunningWorkspaces?: number
        onboardingSettings?: OnboardingSettings
        annotateGitCommits?: boolean
    }
    
    class TimeoutSettings {
        inactivity?: string
        denyUserTimeouts?: boolean
    }
    
    class OnboardingSettings {
        internalLink?: string
        recommendedRepositories?: string[]
        welcomeMessage?: WelcomeMessage
    }
    
    class WelcomeMessage {
        enabled?: boolean
        featuredMemberId?: string
        featuredMemberResolvedAvatarUrl?: string
        message?: string
    }
    
    OrganizationSettings --> TimeoutSettings
    OrganizationSettings --> OnboardingSettings
    OnboardingSettings --> WelcomeMessage
```

Sources:
- [components/gitpod-protocol/src/teams-projects-protocol.ts:228-256](components/gitpod-protocol/src/teams-projects-protocol.ts:228-256)
- [components/gitpod-db/src/typeorm/entity/db-team-settings.ts:1-60](components/gitpod-db/src/typeorm/entity/db-team-settings.ts:1-60)

### Organization Members

Organizations have members with different roles that determine their permissions:

```mermaid
classDiagram
    class OrgMemberInfo {
        userId: string
        fullName?: string
        primaryEmail?: string
        avatarUrl?: string
        role: OrgMemberRole
        memberSince: string
        ownedByOrganization: boolean
    }
    
    class OrgMemberRole {
        <<enumeration>>
        owner
        member
        collaborator
    }
    
    OrgMemberInfo --> OrgMemberRole
```

Sources:
- [components/gitpod-protocol/src/teams-projects-protocol.ts:266-270](components/gitpod-protocol/src/teams-projects-protocol.ts:266-270)
- [components/gitpod-protocol/src/teams-projects-protocol.ts:304-313](components/gitpod-protocol/src/teams-projects-protocol.ts:304-313)

### Projects

Projects represent repositories configured within Gitpod:

```mermaid
classDiagram
    class Project {
        id: string
        name: string
        cloneUrl: string
        teamId: string
        appInstallationId: string
        settings?: ProjectSettings
        creationTime: string
        markedDeleted?: boolean
    }
    
    class ProjectSettings {
        prebuilds?: PrebuildSettings
        workspaceClasses?: WorkspaceClasses
        restrictedWorkspaceClasses?: string[]
        restrictedEditorNames?: string[]
        enableDockerdAuthentication?: boolean
    }
    
    class PrebuildSettings {
        enable?: boolean
        prebuildInterval?: number
        branchStrategy?: PrebuildSettings.BranchStrategy
        branchMatchingPattern?: string
        workspaceClass?: string
        triggerStrategy?: PrebuildSettings.TriggerStrategy
        cloneSettings?: PrebuildSettings.CloneSettings
    }
    
    Project --> ProjectSettings
    ProjectSettings --> PrebuildSettings
```

Sources:
- [components/gitpod-protocol/src/teams-projects-protocol.ts:16-74](components/gitpod-protocol/src/teams-projects-protocol.ts:16-74)
- [components/gitpod-protocol/src/teams-projects-protocol.ts:76-157](components/gitpod-protocol/src/teams-projects-protocol.ts:76-157)
- [components/gitpod-db/src/typeorm/entity/db-project.ts:1-44](components/gitpod-db/src/typeorm/entity/db-project.ts:1-44)

## Core Services

### Organization Service

The `OrganizationService` is the primary service for managing organizations. It handles:

- Creating and deleting organizations
- Managing organization members and their roles
- Managing organization settings
- Handling organization invitations

```mermaid
flowchart TD
    subgraph "OrganizationService"
        createOrg["createOrganization()"]
        updateOrg["updateOrganization()"]
        deleteOrg["deleteOrganization()"]
        getOrg["getOrganization()"]
        listOrgs["listOrganizations()"]
        
        memberOps["Member Operations"]
        addMember["addOrUpdateMember()"]
        removeMember["removeOrganizationMember()"]
        listMembers["listMembers()"]
        
        inviteOps["Invitation Operations"]
        getInvite["getOrCreateInvite()"]
        resetInvite["resetInvite()"]
        joinOrg["joinOrganization()"]
        
        settingsOps["Settings Operations"]
        getSettings["getSettings()"]
        updateSettings["updateSettings()"]
    end
    
    subgraph "Dependencies"
        TeamDB["TeamDB"]
        UserDB["UserDB"]
        Authorizer["Authorizer"]
        ProjectsService["ProjectsService"]
    end
    
    createOrg --> TeamDB
    updateOrg --> TeamDB
    deleteOrg --> TeamDB
    getOrg --> TeamDB
    listOrgs --> TeamDB
    
    memberOps --> TeamDB
    addMember --> TeamDB
    removeMember --> TeamDB
    listMembers --> TeamDB
    
    inviteOps --> TeamDB
    getInvite --> TeamDB
    resetInvite --> TeamDB
    joinOrg --> TeamDB
    
    settingsOps --> TeamDB
    getSettings --> TeamDB
    updateSettings --> TeamDB
    
    deleteOrg --> ProjectsService
    
    OrganizationService --> Authorizer
    OrganizationService --> UserDB
```

Sources:
- [components/server/src/orgs/organization-service.ts:44-1000](components/server/src/orgs/organization-service.ts:44-1000)
- [components/server/src/orgs/organization-service.spec.db.ts:25-1000](components/server/src/orgs/organization-service.spec.db.ts:25-1000)

### Projects Service

The `ProjectsService` manages projects within organizations:

```mermaid
flowchart TD
    subgraph "ProjectsService"
        createProject["createProject()"]
        getProject["getProject()"]
        getProjects["getProjects()"]
        updateProject["updateProject()"]
        deleteProject["deleteProject()"]
        findProjects["findProjects()"]
        findProjectsByCloneUrl["findProjectsByCloneUrl()"]
        setVisibility["setVisibility()"]
    end
    
    subgraph "Dependencies"
        ProjectDB["ProjectDB"]
        Authorizer["Authorizer"]
        HostContextProvider["HostContextProvider"]
        IDEService["IDEService"]
    end
    
    createProject --> ProjectDB
    getProject --> ProjectDB
    getProjects --> ProjectDB
    updateProject --> ProjectDB
    deleteProject --> ProjectDB
    findProjects --> ProjectDB
    findProjectsByCloneUrl --> ProjectDB
    
    ProjectsService --> Authorizer
    createProject --> HostContextProvider
    updateProject --> IDEService
```

Sources:
- [components/server/src/projects/projects-service.ts:51-632](components/server/src/projects/projects-service.ts:51-632)
- [components/server/src/projects/projects-service.spec.db.ts:25-371](components/server/src/projects/projects-service.spec.db.ts:25-371)

## Database Layer

The database layer consists of several implementations that handle persistence for organizations and projects:

### TeamDBImpl

The `TeamDBImpl` class implements the `TeamDB` interface and provides methods for storing and retrieving organization data:

```mermaid
classDiagram
    class TeamDB {
        <<interface>>
        findTeams(offset, limit, orderBy, orderDir, searchTerm?): Promise<{total: number, rows: Team[]}>
        findTeamById(teamId): Promise<Team | undefined>
        findTeamByMembershipId(membershipId): Promise<Team | undefined>
        findMembersByTeam(teamId): Promise<TeamMemberInfo[]>
        findTeamMembership(userId, teamId): Promise<DBTeamMembership | undefined>
        findTeamsByUser(userId): Promise<Team[]>
        findTeamsByUserAsSoleOwner(userId): Promise<Team[]>
        createTeam(userId, name): Promise<Team>
        updateTeam(teamId, team): Promise<Team>
        addMemberToTeam(userId, teamId): Promise<"added" | "already_member">
        setTeamMemberRole(userId, teamId, role): Promise<void>
        removeMemberFromTeam(userId, teamId): Promise<void>
        findTeamMembershipInviteById(inviteId): Promise<TeamMembershipInvite>
        findGenericInviteByTeamId(teamId): Promise<TeamMembershipInvite | undefined>
        resetGenericInvite(teamId): Promise<TeamMembershipInvite>
        deleteTeam(teamId): Promise<void>
        findOrgSettings(teamId): Promise<OrganizationSettings | undefined>
        setOrgSettings(teamId, settings, merge): Promise<OrganizationSettings>
        hasActiveSSO(organizationId): Promise<boolean>
        addOrgEnvironmentVariable(orgId, envVar): Promise<OrgEnvVar>
        updateOrgEnvironmentVariable(orgId, envVar): Promise<OrgEnvVar | undefined>
        getOrgEnvironmentVariableById(id): Promise<OrgEnvVar | undefined>
        findOrgEnvironmentVariableByName(orgId, name): Promise<OrgEnvVar | undefined>
        getOrgEnvironmentVariables(orgId): Promise<OrgEnvVar[]>
        getOrgEnvironmentVariableValues(envVars): Promise<OrgEnvVarWithValue[]>
        deleteOrgEnvironmentVariable(id): Promise<void>
    }
    
    class TeamDBImpl {
        constructor(typeorm, encryptionService, transactionalEM?)
        protected createTransactionalDB(transactionalEM): TeamDB
        private getTeamRepo(): Promise<Repository<DBTeam>>
        private getOrgEnvVarRepo(): Promise<Repository<DBOrgEnvVar>>
        private getMembershipRepo(): Promise<Repository<DBTeamMembership>>
        private getMembershipInviteRepo(): Promise<Repository<DBTeamMembershipInvite>>
        private getOrgSettingsRepo(): Promise<Repository<DBOrgSettings>>
        private getUserRepo(): Promise<Repository<DBUser>>
        private createUniqueSlug(teamRepo, name): Promise<string>
    }
    
    TeamDB <|.. TeamDBImpl
```

Sources:
- [components/gitpod-db/src/team-db.ts:19-66](components/gitpod-db/src/team-db.ts:19-66)
- [components/gitpod-db/src/typeorm/team-db-impl.ts:34-528](components/gitpod-db/src/typeorm/team-db-impl.ts:34-528)
- [components/gitpod-db/src/team-db.spec.db.ts:20-371](components/gitpod-db/src/team-db.spec.db.ts:20-371)

### ProjectDBImpl

The `ProjectDBImpl` class implements the `ProjectDB` interface and provides methods for storing and retrieving project data:

```mermaid
classDiagram
    class ProjectDB {
        <<interface>>
        findProjectById(projectId): Promise<Project | undefined>
        findProjectsByCloneUrl(cloneUrl, organizationId?): Promise<Project[]>
        findProjects(orgID, limit?): Promise<Project[]>
        findProjectsBySearchTerm(args): Promise<{total: number, rows: Project[]}>
        storeProject(project): Promise<Project>
        updateProject(partialProject): Promise<Project>
        markDeleted(projectId): Promise<void>
        findProjectEnvironmentVariableByName(projectId, name): Promise<ProjectEnvVar | undefined>
        addProjectEnvironmentVariable(projectId, envVar): Promise<ProjectEnvVar>
        updateProjectEnvironmentVariable(projectId, envVar): Promise<ProjectEnvVar | undefined>
        getProjectEnvironmentVariables(projectId): Promise<ProjectEnvVar[]>
        getProjectEnvironmentVariableById(variableId): Promise<ProjectEnvVar | undefined>
        deleteProjectEnvironmentVariable(variableId): Promise<void>
        getProjectEnvironmentVariableValues(envVars): Promise<ProjectEnvVarWithValue[]>
        findCachedProjectOverview(projectId): Promise<Project.Overview | undefined>
        storeCachedProjectOverview(projectId, overview): Promise<void>
        getProjectUsage(projectId): Promise<ProjectUsage | undefined>
        updateProjectUsage(projectId, usage): Promise<void>
    }
    
    class ProjectDBImpl {
        constructor(typeorm, encryptionService, transactionalEM?)
        protected createTransactionalDB(transactionalEM): ProjectDB
        private getRepo(): Promise<Repository<DBProject>>
        private getProjectEnvVarRepo(): Promise<Repository<DBProjectEnvVar>>
        private getProjectInfoRepo(): Promise<Repository<DBProjectInfo>>
        private getProjectUsageRepo(): Promise<Repository<DBProjectUsage>>
    }
    
    ProjectDB <|.. ProjectDBImpl
```

Sources:
- [components/gitpod-db/src/project-db.ts:10-46](components/gitpod-db/src/project-db.ts:10-46)
- [components/gitpod-db/src/typeorm/project-db-impl.ts:29-283](components/gitpod-db/src/typeorm/project-db-impl.ts:29-283)
- [components/gitpod-db/src/project-db.spec.db.ts:18-371](components/gitpod-db/src/project-db.spec.db.ts:18-371)

## Authorization System

The authorization system controls what actions users can perform on organizations and projects:

```mermaid
flowchart TD
    subgraph "Authorization Flow"
        User["User Request"]
        Auth["Authorizer"]
        Service["Service Layer"]
        DB["Database Layer"]
        
        User -->|"Request with userId"| Service
        Service -->|"checkPermissionOnOrganization(userId, permission, orgId)"| Auth
        Service -->|"checkPermissionOnProject(userId, permission, projectId)"| Auth
        Auth -->|"hasPermissionOnOrganization()"| Auth
        Auth -->|"hasPermissionOnProject()"| Auth
        Auth -->|"Query permissions"| DB
        Auth -->|"Allow/Deny"| Service
        Service -->|"Proceed if allowed"| DB
    end
```

The main permissions for organizations include:
- `read_info`: View organization details
- `write_info`: Update organization details
- `delete`: Delete the organization
- `read_members`: View organization members
- `write_members`: Add/remove members
- `invite_members`: Create/reset invites
- `read_settings`: View organization settings
- `write_settings`: Update organization settings

The main permissions for projects include:
- `read_info`: View project details
- `write_info`: Update project details
- `delete`: Delete the project
- `read_prebuild`: View project prebuilds

Sources:
- [components/server/src/orgs/organization-service.ts:62-490](components/server/src/orgs/organization-service.ts:62-490)
- [components/server/src/projects/projects-service.ts:70-505](components/server/src/projects/projects-service.ts:70-505)

## API Layer

The API layer exposes organization and project functionality to clients:

### Public API (gRPC/Connect)

The public API is implemented using gRPC/Connect and provides methods for managing organizations and projects:

```mermaid
classDiagram
    class OrganizationServiceAPI {
        constructor(orgService, apiConverter)
        listOrganizationWorkspaceClasses(req, _): Promise<ListOrganizationWorkspaceClassesResponse>
        createOrganization(req, _): Promise<CreateOrganizationResponse>
        getOrganization(req, _): Promise<GetOrganizationResponse>
        updateOrganization(req, _): Promise<UpdateOrganizationResponse>
        listOrganizations(req, _): Promise<ListOrganizationsResponse>
        deleteOrganization(req, _): Promise<DeleteOrganizationResponse>
        getOrganizationInvitation(req, _): Promise<GetOrganizationInvitationResponse>
        joinOrganization(req, _): Promise<JoinOrganizationResponse>
        resetOrganizationInvitation(req, _): Promise<ResetOrganizationInvitationResponse>
        listOrganizationMembers(req, _): Promise<ListOrganizationMembersResponse>
        updateOrganizationMember(req, _): Promise<UpdateOrganizationMemberResponse>
        deleteOrganizationMember(req, _): Promise<DeleteOrganizationMemberResponse>
        getOrganizationSettings(req, _): Promise<GetOrganizationSettingsResponse>
        updateOrganizationSettings(req, _): Promise<UpdateOrganizationSettingsResponse>
        getOrganizationMaintenanceMode(req, _): Promise<GetOrganizationMaintenanceModeResponse>
        setOrganizationMaintenanceMode(req, _): Promise<SetOrganizationMaintenanceModeResponse>
        getMaintenanceNotification(req, _): Promise<GetMaintenanceNotificationResponse>
        setMaintenanceNotification(req, _): Promise<SetMaintenanceNotificationResponse>
    }
```

The `PublicAPIConverter` class handles conversion between internal protocol types and public API types:

```mermaid
classDiagram
    class PublicAPIConverter {
        toOrganization(org): Organization
        fromOrganizationRole(role): OrgMemberRole
        toOrganizationRole(role): OrganizationRole
        toOrganizationMember(member): OrganizationMember
        toOrganizationSettings(settings): OrganizationSettings
        fromOrganizationSettings(settings): OrganizationSettings
        toTimeoutSettings(settings): TimeoutSettings
        fromTimeoutSettings(settings): TimeoutSettings
        toOnboardingSettings(settings): OnboardingSettings
        fromOnboardingSettings(settings): OnboardingSettings
        toWelcomeMessage(message): OnboardingSettings_WelcomeMessage
        fromWelcomeMessage(message): WelcomeMessage
    }
```

Sources:
- [components/server/src/api/organization-service-api.ts:58-1000](components/server/src/api/organization-service-api.ts:58-1000)
- [components/public-api/typescript-common/src/public-api-converter.ts:211-1000](components/public-api/typescript-common/src/public-api-converter.ts:211-1000)
- [components/public-api/gitpod/v1/organization.proto:1-1000](components/public-api/gitpod/v1/organization.proto:1-1000)

### Dashboard Client

The dashboard uses client libraries to interact with the API:

```mermaid
flowchart TD
    subgraph "Dashboard Client"
        ReactApp["React Dashboard App"]
        Hooks["React Query Hooks"]
        Client["JSON-RPC Organization Client"]
        
        ReactApp -->|"useUpdateOrgSettingsMutation()"| Hooks
        Hooks -->|"updateOrganizationSettings()"| Client
        Client -->|"HTTP/JSON-RPC"| Server
    end
    
    subgraph "Server"
        API["Organization API"]
        Service["Organization Service"]
        
        API --> Service
    end
```

Sources:
- [components/dashboard/src/data/organizations/update-org-settings-mutation.ts:21-68](components/dashboard/src/data/organizations/update-org-settings-mutation.ts:21-68)
- [components/dashboard/src/service/json-rpc-organization-client.ts:53-1000](components/dashboard/src/service/json-rpc-organization-client.ts:53-1000)

## Key Workflows

### Creating an Organization

```mermaid
sequenceDiagram
    participant User
    participant OrgService as OrganizationService
    participant TeamDB
    participant Auth as Authorizer
    
    User->>OrgService: createOrganization(userId, name)
    OrgService->>TeamDB: transaction(async (db) => {...})
    TeamDB->>TeamDB: createUniqueSlug(teamRepo, name)
    TeamDB->>TeamDB: teamRepo.save(team)
    TeamDB->>TeamDB: membershipRepo.save({id, teamId, userId, role: "owner"})
    TeamDB-->>OrgService: team
    OrgService->>TeamDB: resetGenericInvite(team.id)
    OrgService->>Auth: addOrganization(userId, team.id, members, [])
    OrgService-->>User: organization
```

Sources:
- [components/server/src/orgs/organization-service.ts:155-200](components/server/src/orgs/organization-service.ts:155-200)
- [components/gitpod-db/src/typeorm/team-db-impl.ts:202-245](components/gitpod-db/src/typeorm/team-db-impl.ts:202-245)

### Creating a Project

```mermaid
sequenceDiagram
    participant User
    participant ProjectsService
    participant Auth as Authorizer
    participant HostContext as HostContextProvider
    participant ProjectDB
    
    User->>ProjectsService: createProject(params, installer, projectSettingsDefaults)
    ProjectsService->>Auth: checkPermissionOnOrganization(installer.id, "create_project", teamId)
    ProjectsService->>HostContext: get(parsedUrl.host)
    ProjectsService->>HostContext: repoProvider.hasReadAccess(installer, owner, repo)
    ProjectsService->>ProjectDB: transaction(async (db) => {...})
    ProjectDB->>ProjectDB: db.storeProject(project)
    ProjectsService->>Auth: addProjectToOrg(installer.id, teamId, project.id)
    ProjectsService->>Auth: setProjectVisibility(installer.id, project.id, teamId, "org-public")
    ProjectsService-->>User: project
```

Sources:
- [components/server/src/projects/projects-service.ts:240-326](components/server/src/projects/projects-service.ts:240-326)

### Managing Organization Members

```mermaid
sequenceDiagram
    participant User
    participant OrgService as OrganizationService
    participant Auth as Authorizer
    participant TeamDB
    
    User->>OrgService: addOrUpdateMember(userId, orgId, memberId, role, opts)
    OrgService->>Auth: checkPermissionOnOrganization(userId, "write_members", orgId)
    OrgService->>TeamDB: getSettings(userId, orgId)
    OrgService->>TeamDB: transaction(async (teamDB, txCtx) => {...})
    TeamDB->>TeamDB: findMembersByTeam(orgId)
    TeamDB->>TeamDB: addMemberToTeam(memberId, orgId)
    TeamDB->>TeamDB: setTeamMemberRole(memberId, orgId, role)
    OrgService->>Auth: addOrganizationRole(orgId, memberId, role)
    OrgService-->>User: void
```

Sources:
- [components/server/src/orgs/organization-service.ts:360-428](components/server/src/orgs/organization-service.ts:360-428)
- [components/gitpod-db/src/typeorm/team-db-impl.ts:289-336](components/gitpod-db/src/typeorm/team-db-impl.ts:289-336)

## Environment Variables

Both organizations and projects can have environment variables:

```mermaid
flowchart TD
    subgraph "Environment Variables"
        OrgEnvVar["Organization Environment Variables"]
        ProjectEnvVar["Project Environment Variables"]
        
        OrgEnvVar -->|"Accessible to all projects in org"| Workspace
        ProjectEnvVar -->|"Accessible to specific project"| Workspace
    end
    
    subgraph "Database Tables"
        DBOrgEnvVar["DBOrgEnvVar Table"]
        DBProjectEnvVar["DBProjectEnvVar Table"]
        
        OrgEnvVar --- DBOrgEnvVar
        ProjectEnvVar --- DBProjectEnvVar
    end
    
    subgraph "API Methods"
        AddOrgEnvVar["addOrgEnvironmentVariable()"]
        UpdateOrgEnvVar["updateOrgEnvironmentVariable()"]
        GetOrgEnvVars["getOrgEnvironmentVariables()"]
        DeleteOrgEnvVar["deleteOrgEnvironmentVariable()"]
        
        AddProjectEnvVar["addProjectEnvironmentVariable()"]
        UpdateProjectEnvVar["updateProjectEnvironmentVariable()"]
        GetProjectEnvVars["getProjectEnvironmentVariables()"]
        DeleteProjectEnvVar["deleteProjectEnvironmentVariable()"]
    end
```

Sources:
- [components/gitpod-db/src/typeorm/team-db-impl.ts:447-517](components/gitpod-db/src/typeorm/team-db-impl.ts:447-517)
- [components/gitpod-db/src/typeorm/project-db-impl.ts:177-248](components/gitpod-db/src/typeorm/project-db-impl.ts:177-248)

## Conclusion

The Organizations and Projects Management system in Gitpod provides a robust framework for managing collaborative development environments. It enables users to create organizations, manage members with different roles, configure projects, and set environment variables at different levels of the hierarchy.

The system is built on a layered architecture with clear separation between:
- Data models (defined in protocol files)
- Database layer (implementing persistence)
- Service layer (implementing business logic)
- API layer (exposing functionality to clients)

This architecture ensures that the system is maintainable, extensible, and provides a consistent experience across different clients.

---

# Page: Configuration and Deployment Components

# Configuration and Deployment Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/common-go/baseserver/metrics.go](components/common-go/baseserver/metrics.go)
- [components/public-api-server/cmd/root.go](components/public-api-server/cmd/root.go)
- [components/public-api-server/cmd/run.go](components/public-api-server/cmd/run.go)
- [components/public-api/go/config/config.go](components/public-api/go/config/config.go)
- [components/server/go/BUILD.yaml](components/server/go/BUILD.yaml)
- [components/server/go/go.sum](components/server/go/go.sum)
- [components/server/go/pkg/lib/cookie.go](components/server/go/pkg/lib/cookie.go)
- [components/server/src/config.ts](components/server/src/config.ts)
- [install/installer/pkg/components/auth/config.go](install/installer/pkg/components/auth/config.go)
- [install/installer/pkg/components/auth/config_test.go](install/installer/pkg/components/auth/config_test.go)
- [install/installer/pkg/components/public-api-server/configmap.go](install/installer/pkg/components/public-api-server/configmap.go)
- [install/installer/pkg/components/public-api-server/configmap_test.go](install/installer/pkg/components/public-api-server/configmap_test.go)
- [install/installer/pkg/components/public-api-server/constants.go](install/installer/pkg/components/public-api-server/constants.go)
- [install/installer/pkg/components/public-api-server/deployment.go](install/installer/pkg/components/public-api-server/deployment.go)
- [install/installer/pkg/components/public-api-server/deployment_test.go](install/installer/pkg/components/public-api-server/deployment_test.go)
- [install/installer/pkg/components/public-api-server/networkpolicy.go](install/installer/pkg/components/public-api-server/networkpolicy.go)
- [install/installer/pkg/components/public-api-server/networkpolicy_test.go](install/installer/pkg/components/public-api-server/networkpolicy_test.go)
- [install/installer/pkg/components/public-api-server/objects.go](install/installer/pkg/components/public-api-server/objects.go)
- [install/installer/pkg/components/public-api-server/objects_test.go](install/installer/pkg/components/public-api-server/objects_test.go)
- [install/installer/pkg/components/public-api-server/rolebinding.go](install/installer/pkg/components/public-api-server/rolebinding.go)
- [install/installer/pkg/components/public-api-server/service.go](install/installer/pkg/components/public-api-server/service.go)
- [install/installer/pkg/components/server/configmap.go](install/installer/pkg/components/server/configmap.go)
- [install/installer/pkg/components/server/configmap_test.go](install/installer/pkg/components/server/configmap_test.go)
- [install/installer/pkg/components/server/constants.go](install/installer/pkg/components/server/constants.go)
- [install/installer/pkg/components/server/deployment.go](install/installer/pkg/components/server/deployment.go)
- [install/installer/pkg/components/server/types.go](install/installer/pkg/components/server/types.go)
- [install/installer/pkg/config/v1/experimental/experimental.go](install/installer/pkg/config/v1/experimental/experimental.go)

</details>



This document describes the configuration management and deployment systems within Gitpod. It covers how server configuration is structured, how experimental settings are managed, and how deployment components generate the necessary Kubernetes resources for running Gitpod services.

## Overview of Configuration System

Gitpod's configuration system provides a hierarchical approach to managing settings, with base configuration, experimental overrides, and deployment-specific customizations. The system supports both compile-time configuration through Go structs and runtime configuration through ConfigMaps and environment variables.

### Configuration Flow Diagram

```mermaid
flowchart TD
    BaseConfig["Base Config
    config.Config"] --> ExperimentalConfig["Experimental Config
    experimental.Config"]
    ExperimentalConfig --> ServerConfigSerialized["Server Config
    ConfigSerialized"]
    ServerConfigSerialized --> ServerConfigMap["Server ConfigMap
    server-config"]
    ServerConfigMap --> ServerDeployment["Server Deployment
    server"]
    
    ExperimentalConfig --> PublicAPIConfig["Public API Config
    config.Configuration"]
    PublicAPIConfig --> PublicAPIConfigMap["Public API ConfigMap
    public-api-server"]
    PublicAPIConfigMap --> PublicAPIDeployment["Public API Deployment
    public-api-server"]
    
    ServerConfigMap --> ServerContainer["Server Container
    CONFIG_PATH=/config/config.json"]
    PublicAPIConfigMap --> PublicAPIContainer["Public API Container
    --config=/config.json"]
    
    Secrets["Kubernetes Secrets"] --> ServerContainer
    Secrets --> PublicAPIContainer
```

Sources:
- [install/installer/pkg/config/v1/experimental/experimental.go:25-33]()
- [install/installer/pkg/components/server/configmap.go:27-314]()
- [install/installer/pkg/components/public-api-server/configmap.go:30-119]()

## Experimental Configuration Framework

The experimental configuration system provides a mechanism for testing and deploying features that are not yet part of the stable API. The `experimental.Config` struct contains all experimental settings and includes a disclaimer that these settings may change without notice.

### Configuration Structure Diagram

```mermaid
classDiagram
    class Config {
        +Workspace *WorkspaceConfig
        +WebApp *WebAppConfig
        +IDE *IDEConfig
        +Common *CommonConfig
        +Overrides *[]Overrides
        +AgentSmith *agentSmith.Config
    }
    
    class WorkspaceConfig {
        +Tracing *Tracing
        +Stage string
        +SchedulerName string
        +HostURL string
        +WorkspaceClusterHost string
        +CPULimits struct
        +IOLimits struct
        +NetworkLimits struct
        +WorkspaceClasses map[string]WorkspaceClass
        +WSProxy struct
    }
    
    class WebAppConfig {
        +PublicAPI *PublicAPIConfig
        +PublicURL string
        +Server *ServerConfig
        +ProxyConfig *ProxyConfig
        +WorkspaceManagerBridge *WsManagerBridgeConfig
        +Usage *UsageConfig
        +WorkspaceClasses []WebAppWorkspaceClass
        +Stripe *StripeConfig
        +IAM *IAMConfig
        +SpiceDB *SpiceDBConfig
        +Redis *RedisConfig
    }
    
    class ServerConfig {
        +WorkspaceDefaults WorkspaceDefaults
        +OAuthServer OAuthServer
        +Session Session
        +GithubApp *GithubApp
        +StripeSecret string
        +LinkedInSecret string
        +DisableDynamicAuthProviderLogin bool
        +EnableLocalApp *bool
        +RunDbDeleter *bool
        +DisableWorkspaceGarbageCollection bool
        +IsDedicatedInstallation bool
    }
    
    Config --> WorkspaceConfig
    Config --> WebAppConfig
    WebAppConfig --> ServerConfig
```

Sources:
- [install/installer/pkg/config/v1/experimental/experimental.go:25-33]()
- [install/installer/pkg/config/v1/experimental/experimental.go:50-132]()
- [install/installer/pkg/config/v1/experimental/experimental.go:196-220]()
- [install/installer/pkg/config/v1/experimental/experimental.go:258-280]()

## Server Configuration Components

The server configuration system transforms experimental settings into a structured configuration that the server can consume. The main components are `ConfigSerialized` (TypeScript) and the corresponding Go struct for the installer.

### Configuration Transformation Flow

The installer reads experimental configuration and generates a `ConfigSerialized` struct that contains all runtime settings:

```mermaid
flowchart TD
    ExperimentalConfig["experimental.Config"] --> ConfigMapFunction["configmap() function"]
    ConfigMapFunction --> ConfigSerialized["ConfigSerialized struct"]
    ConfigSerialized --> JSONString["JSON string"]
    JSONString --> ServerConfigMap["server-config ConfigMap"]
    
    subgraph "Key Configuration Areas"
        WorkspaceSettings["Workspace Settings"]
        AuthSettings["Authentication Settings"]
        GarbageCollection["Garbage Collection"]
        PaymentSettings["Payment Settings"]
        RateLimiting["Rate Limiting"]
    end
    
    ConfigSerialized --> WorkspaceSettings
    ConfigSerialized --> AuthSettings
    ConfigSerialized --> GarbageCollection
    ConfigSerialized --> PaymentSettings
    ConfigSerialized --> RateLimiting
    
    ServerConfigMap --> ServerPod["Server Pod
    CONFIG_PATH=/config/config.json"]
```

The `configmap()` function handles the transformation by:
1. Reading experimental configuration with `ctx.WithExperimental()`
2. Setting defaults for missing values
3. Generating secrets and random values where needed
4. Marshaling the final configuration to JSON

Sources:
- [install/installer/pkg/components/server/configmap.go:27-314]()
- [install/installer/pkg/components/server/types.go:17-66]()
- [components/server/src/config.ts:106-277]()

### Workspace Configuration Management

Workspace settings control how workspaces are created and managed:

| Configuration | Location | Purpose |
|---------------|----------|---------|
| `WorkspaceDefaults` | `ConfigSerialized.WorkspaceDefaults` | Default workspace image, timeouts, feature flags |
| `WorkspaceClasses` | `ConfigSerialized.WorkspaceClasses` | Available workspace resource classes |
| `WorkspaceGarbageCollection` | `ConfigSerialized.WorkspaceGarbageCollection` | Cleanup intervals and retention policies |
| `WorkspaceHeartbeat` | `ConfigSerialized.WorkspaceHeartbeat` | Health check configuration |

Sources:
- [install/installer/pkg/components/server/types.go:137-148]()
- [install/installer/pkg/components/server/configmap.go:130-159]()
- [components/server/src/config.ts:66-101]()

## Deployment Configuration

Deployment configuration manages how Gitpod services are deployed to Kubernetes. The deployment functions create Kubernetes resources with proper configuration, secrets, and environment variables.

### Server Deployment Configuration

The server deployment is generated by the `deployment()` function which creates an `appsv1.Deployment` with the following key components:

```mermaid
flowchart TD
    DeploymentFunction["deployment() function"] --> ConfigMapHash["ConfigMap Hash Calculation"]
    ConfigMapHash --> DeploymentSpec["appsv1.DeploymentSpec"]
    
    DeploymentSpec --> PodTemplateSpec["corev1.PodTemplateSpec"]
    PodTemplateSpec --> InitContainers["Init Containers"]
    PodTemplateSpec --> ServerContainer["Server Container"]
    PodTemplateSpec --> KubeRBACProxy["KubeRBACProxy Container"]
    
    InitContainers --> DatabaseMigrationWaiter["DatabaseMigrationWaiterContainer"]
    InitContainers --> RedisWaiter["RedisWaiterContainer"]
    
    ServerContainer --> Environment["Environment Variables"]
    ServerContainer --> VolumeMounts["Volume Mounts"]
    ServerContainer --> ResourceRequirements["Resource Requirements"]
    ServerContainer --> HealthProbes["Health Probes"]
    
    Environment --> DatabaseEnv["Database Environment"]
    Environment --> TracingEnv["Tracing Environment"] 
    Environment --> AnalyticsEnv["Analytics Environment"]
    Environment --> ConfigcatEnv["ConfigCat Environment"]
    
    VolumeMounts --> ConfigMount["Config Mount /config"]
    VolumeMounts --> AuthProviders["Auth Provider Secrets"]
    VolumeMounts --> TwilioSecret["Twilio Secret"]
    VolumeMounts --> StripeSecret["Stripe Secret"]
    VolumeMounts --> GitHubAppCert["GitHub App Certificate"]
```

### Deployment Environment Variables

The deployment sets up various environment variables through helper functions:

| Environment Function | Purpose | Variables Set |
|---------------------|---------|---------------|
| `common.DefaultEnv()` | Basic service configuration | `LOG_LEVEL`, service discovery |
| `common.DatabaseEnv()` | Database connection | Database credentials and connection info |
| `common.WebappTracingEnv()` | Distributed tracing | `JAEGER_*` configuration |
| `common.AnalyticsEnv()` | Analytics configuration | Analytics service endpoints |
| `common.ConfigcatEnv()` | Feature flag service | ConfigCat API configuration |

Sources:
- [install/installer/pkg/components/server/deployment.go:35-473]()
- [install/installer/pkg/components/server/deployment.go:81-111]()

### Public API Server Deployment

The Public API server has its own deployment configuration with similar patterns but focused on API-specific requirements:

```mermaid
flowchart TD
    PublicAPIDeployment["public-api-server deployment()"] --> PublicAPIContainer["Public API Container"]
    PublicAPIContainer --> Args["Container Args"]
    PublicAPIContainer --> PublicAPIEnv["Environment Variables"]
    PublicAPIContainer --> PublicAPIVolumes["Volume Mounts"]
    
    Args --> RunCommand["run"]
    Args --> ConfigFlag["--config=/config.json"]
    Args --> JSONLogFlag["--json-log=true"]
    
    PublicAPIVolumes --> ConfigMapVolume["ConfigMap Volume"]
    PublicAPIVolumes --> DatabaseSecret["Database Secret"]
    PublicAPIVolumes --> StripeWebhookSecret["Stripe Webhook Secret"]
    PublicAPIVolumes --> PATSigningKey["Personal Access Token Signing Key"]
    PublicAPIVolumes --> AuthPKI["Auth PKI Secrets"]
```

Sources:
- [install/installer/pkg/components/public-api-server/deployment.go:32-197]()
- [install/installer/pkg/components/public-api-server/deployment.go:135-139]()

## ConfigMap Generation

ConfigMaps provide configuration data to running containers. The installer generates different ConfigMaps for different services, each with service-specific configuration requirements.

### Server ConfigMap Generation

The server ConfigMap is generated by the `configmap()` function in the server package:

```mermaid
flowchart TD
    ConfigMapFunction["configmap() function"] --> ExperimentalAccess["ctx.WithExperimental()"]
    ExperimentalAccess --> DefaultGeneration["Generate Defaults"]
    DefaultGeneration --> ConfigConstruction["ConfigSerialized Construction"]
    ConfigConstruction --> JSONMarshaling["common.ToJSONString()"]
    JSONMarshaling --> ConfigMapObject["corev1.ConfigMap"]
    
    subgraph "Default Generation"
        JWTSecret["Random JWT Secret"]
        SessionSecret["Session Secret"]
        WorkspaceImage["Workspace Image URL"]
        RedisConfig["Redis Configuration"]
        AuthConfig["Auth PKI Configuration"]
    end
    
    DefaultGeneration --> JWTSecret
    DefaultGeneration --> SessionSecret
    DefaultGeneration --> WorkspaceImage
    DefaultGeneration --> RedisConfig
    DefaultGeneration --> AuthConfig
    
    ConfigMapObject --> ServerPod["Server Pod Mounts
    /config/config.json"]
```

Key configuration sections generated:
- `WorkspaceDefaults`: Default workspace image and settings
- `GitHubApp`: GitHub App integration settings  
- `WorkspaceGarbageCollection`: Cleanup policies and intervals
- `RateLimiter`: API rate limiting configuration
- `WorkspaceClasses`: Available workspace resource classes

Sources:
- [install/installer/pkg/components/server/configmap.go:27-314]()
- [install/installer/pkg/components/server/configmap.go:196-294]()

### Public API ConfigMap Generation

The Public API server has its own ConfigMap with API-specific configuration:

| Configuration Field | Purpose |
|---------------------|---------|
| `PublicURL` | External URL for the Public API |
| `GitpodServiceURL` | Internal connection to main Gitpod server |
| `BillingServiceAddress` | Connection to usage/billing service |
| `SessionServiceAddress` | Connection to session management |
| `StripeWebhookSigningSecretPath` | Path to Stripe webhook validation secret |
| `PersonalAccessTokenSigningKeyPath` | Path to PAT signing key |
| `DatabaseConfigPath` | Path to database configuration |

Sources:
- [install/installer/pkg/components/public-api-server/configmap.go:30-119]()
- [components/public-api/go/config/config.go:11-74]()

## Environment Variables and Secrets Management

The deployment system manages environment variables and secrets through a structured approach that separates configuration data from sensitive information.

### Environment Variable Management

Environment variables are set through helper functions that group related configuration:

```mermaid
flowchart TD
    DeploymentEnv["Deployment Environment Setup"] --> MergeEnv["common.MergeEnv()"]
    MergeEnv --> DefaultEnv["common.DefaultEnv()"]
    MergeEnv --> DatabaseEnv["common.DatabaseEnv()"]
    MergeEnv --> TracingEnv["common.WebappTracingEnv()"]
    MergeEnv --> AnalyticsEnv["common.AnalyticsEnv()"]
    MergeEnv --> ConfigcatEnv["common.ConfigcatEnv()"]
    MergeEnv --> CustomEnv["Custom Environment Variables"]
    
    DefaultEnv --> ServiceDiscovery["Service Discovery Variables"]
    DatabaseEnv --> DatabaseConnection["Database Connection Info"]
    TracingEnv --> JaegerConfig["Jaeger Tracing Configuration"]
    AnalyticsEnv --> AnalyticsEndpoints["Analytics Service Endpoints"]
    ConfigcatEnv --> FeatureFlags["Feature Flag Configuration"]
    
    CustomEnv --> ConfigPath["CONFIG_PATH=/config/config.json"]
    CustomEnv --> NodeEnv["NODE_ENV=production"]
    CustomEnv --> WSManagerConfig["WSMAN_CFG_MANAGERS"]
    CustomEnv --> NodeCerts["NODE_EXTRA_CA_CERTS"]
```

### Secrets Management

Secrets are mounted as volumes and accessed through file paths:

| Secret Type | Volume Name | Mount Path | Purpose |
|-------------|-------------|------------|---------|
| Auth Providers | `auth-provider-{i}` | `/gitpod/auth-providers/{name}` | OAuth provider configurations |
| Stripe | `stripe-secret` | `/stripe-secret` | Payment processing credentials |
| LinkedIn | `linkedin-secret` | `/linkedin-secret` | LinkedIn OAuth credentials |
| GitHub App | `github-app-cert-secret` | configurable | GitHub App private key |
| Admin Credentials | `admin-credentials` | `/credentials/admin` | Admin access credentials |
| Twilio | `twilio-secret-volume` | `/twilio-config` | SMS/phone verification |

Sources:
- [install/installer/pkg/components/server/deployment.go:81-111]()
- [install/installer/pkg/components/server/deployment.go:159-298]()

### Experimental Configuration Access

The installer uses a pattern for accessing experimental configuration safely:

```go
_ = ctx.WithExperimental(func(cfg *experimental.Config) error {
    if cfg.WebApp != nil && cfg.WebApp.Server != nil {
        // Access experimental settings
        if cfg.WebApp.Server.EnableLocalApp != nil {
            enableLocalApp = *cfg.WebApp.Server.EnableLocalApp
        }
    }
    return nil
})
```

This pattern:
1. Safely checks for nil configuration sections
2. Provides default values when experimental config is not set
3. Allows configuration override without breaking existing deployments
4. Maintains backwards compatibility

Sources:
- [install/installer/pkg/components/server/configmap.go:60-66]()
- [install/installer/pkg/components/server/deployment.go:127-147]()

## Dashboard Integration

The dashboard (frontend) periodically refreshes JWT tokens to maintain the session. It also handles session management on the client side.

```javascript
// Dashboard code that refreshes JWT cookie
const refetchCookie = async () => {
    await fetch("/api/auth/jwt-cookie", {
        credentials: "include",
    })
        .then((resp) => resp.text())
        .then((text) => console.log(`Completed JWT Cookie refresh: ${text}`))
        .catch((err) => {
            console.log("Failed to update jwt-cookie", err);
        });
};

// Schedule periodic refresh
const frequencyMs = 1000 * 60 * 5; // 5 mins
if (!_gp.jwttimer) {
    // Store the timer on the window, to avoid queuing up multiple
    _gp.jwtTimer = setInterval(refetchCookie, frequencyMs);
    setTimeout(refetchCookie, 20_000);
}
```

Sources:
- [components/dashboard/src/user-context.tsx:21-63](components/dashboard/src/user-context.tsx:21-63)

## Metrics and Monitoring

The authentication system collects metrics to monitor login success rates, session management, and potential issues:

```javascript
// Report successful login
reportLoginCompleted("succeeded", "git");

// Report JWT cookie issuance
reportJWTCookieIssued();

// Report failed login attempt
reportLoginCompleted("failed", "git");
```

Sources:
- [components/server/src/prometheus-metrics.ts:73-119](components/server/src/prometheus-metrics.ts:73-119)
- [components/server/src/auth/login-completion-handler.ts:107-110](components/server/src/auth/login-completion-handler.ts:107-110)

## Special Authentication Flows

### Admin User Authentication

Gitpod supports a special flow for admin authentication using one-time tokens:

```mermaid
flowchart TD
    A["Admin with one-time token"] --> B["/login/ots/admin/:token"]
    B --> C["Validate one-time token"]
    C --> D{"Token valid?"}
    D -->|"Yes"| E["Find admin user"]
    D -->|"No"| F["Redirect to error page"]
    E --> G["Create JWT session"]
    G --> H["Redirect to settings"]
```

Sources:
- [components/server/src/user/user-controller.ts:132-196](components/server/src/user/user-controller.ts:132-196)

### Cross-Domain Authentication

For sub-domain authentication (e.g., when accessing a workspace), Gitpod supports authentication through one-time secrets:

```mermaid
flowchart TD
    A["Login on subdomain"] --> B["LoginCompletionHandler.complete()"]
    B --> C{"Is base domain?"}
    C -->|"Yes"| D["Issue JWT cookie directly"]
    C -->|"No"| E["Create one-time secret"]
    E --> F["Redirect to base domain with OTS"]
    F --> G["/login/ots/:userId/:key"]
    G --> H["Validate OTS"]
    H --> I["Issue JWT cookie"]
    I --> J["Redirect to original URL"]
```

Sources:
- [components/server/src/auth/login-completion-handler.ts:84-101](components/server/src/auth/login-completion-handler.ts:84-101)
- [components/server/src/user/user-controller.ts:198-227](components/server/src/user/user-controller.ts:198-227)

## Conclusion

The authentication and session management system in Gitpod provides a secure, flexible framework for user authentication and session maintenance. It supports multiple authentication methods, ensures proper session security, and integrates with various identity providers.

---

# Page: Workspace Management

# Workspace Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/common-go/kubernetes/kubernetes.go](components/common-go/kubernetes/kubernetes.go)
- [components/common-go/watch/file.go](components/common-go/watch/file.go)
- [components/ws-daemon/pkg/container/container.go](components/ws-daemon/pkg/container/container.go)
- [components/ws-daemon/pkg/controller/mock.go](components/ws-daemon/pkg/controller/mock.go)
- [components/ws-daemon/pkg/controller/snapshot_controller.go](components/ws-daemon/pkg/controller/snapshot_controller.go)
- [components/ws-daemon/pkg/controller/workspace_controller.go](components/ws-daemon/pkg/controller/workspace_controller.go)
- [components/ws-daemon/pkg/controller/workspace_operations.go](components/ws-daemon/pkg/controller/workspace_operations.go)
- [components/ws-daemon/pkg/controller/workspace_provider.go](components/ws-daemon/pkg/controller/workspace_provider.go)
- [components/ws-daemon/pkg/daemon/markunmount.go](components/ws-daemon/pkg/daemon/markunmount.go)
- [components/ws-daemon/pkg/netlimit/config.go](components/ws-daemon/pkg/netlimit/config.go)
- [components/ws-daemon/pkg/netlimit/netlimit.go](components/ws-daemon/pkg/netlimit/netlimit.go)
- [components/ws-manager-api/README.md](components/ws-manager-api/README.md)
- [components/ws-manager-api/core.proto](components/ws-manager-api/core.proto)
- [components/ws-manager-api/go/config/config.go](components/ws-manager-api/go/config/config.go)
- [components/ws-manager-api/go/core.pb.go](components/ws-manager-api/go/core.pb.go)
- [components/ws-manager-api/go/core_grpc.pb.go](components/ws-manager-api/go/core_grpc.pb.go)
- [components/ws-manager-api/go/crd/v1/workspace_types.go](components/ws-manager-api/go/crd/v1/workspace_types.go)
- [components/ws-manager-api/go/crd/v1/zz_generated.deepcopy.go](components/ws-manager-api/go/crd/v1/zz_generated.deepcopy.go)
- [components/ws-manager-api/go/mock/mock.go](components/ws-manager-api/go/mock/mock.go)
- [components/ws-manager-api/typescript/src/core_grpc_pb.d.ts](components/ws-manager-api/typescript/src/core_grpc_pb.d.ts)
- [components/ws-manager-api/typescript/src/core_grpc_pb.js](components/ws-manager-api/typescript/src/core_grpc_pb.js)
- [components/ws-manager-api/typescript/src/core_pb.d.ts](components/ws-manager-api/typescript/src/core_pb.d.ts)
- [components/ws-manager-api/typescript/src/core_pb.js](components/ws-manager-api/typescript/src/core_pb.js)
- [components/ws-manager-api/typescript/src/promisified-client.ts](components/ws-manager-api/typescript/src/promisified-client.ts)
- [components/ws-manager-mk2/BUILD.yaml](components/ws-manager-mk2/BUILD.yaml)
- [components/ws-manager-mk2/Makefile](components/ws-manager-mk2/Makefile)
- [components/ws-manager-mk2/cmd/sample-workspace/main.go](components/ws-manager-mk2/cmd/sample-workspace/main.go)
- [components/ws-manager-mk2/config/crd/bases/workspace.gitpod.io_snapshots.yaml](components/ws-manager-mk2/config/crd/bases/workspace.gitpod.io_snapshots.yaml)
- [components/ws-manager-mk2/config/crd/bases/workspace.gitpod.io_workspaces.yaml](components/ws-manager-mk2/config/crd/bases/workspace.gitpod.io_workspaces.yaml)
- [components/ws-manager-mk2/config/manager/manager.yaml](components/ws-manager-mk2/config/manager/manager.yaml)
- [components/ws-manager-mk2/config/samples/workspace_v1_workspace.yaml](components/ws-manager-mk2/config/samples/workspace_v1_workspace.yaml)
- [components/ws-manager-mk2/config/webhook/manifests.yaml](components/ws-manager-mk2/config/webhook/manifests.yaml)
- [components/ws-manager-mk2/controllers/create.go](components/ws-manager-mk2/controllers/create.go)
- [components/ws-manager-mk2/controllers/maintenance_controller.go](components/ws-manager-mk2/controllers/maintenance_controller.go)
- [components/ws-manager-mk2/controllers/metrics.go](components/ws-manager-mk2/controllers/metrics.go)
- [components/ws-manager-mk2/controllers/status.go](components/ws-manager-mk2/controllers/status.go)
- [components/ws-manager-mk2/controllers/subscriber_controller.go](components/ws-manager-mk2/controllers/subscriber_controller.go)
- [components/ws-manager-mk2/controllers/suite_test.go](components/ws-manager-mk2/controllers/suite_test.go)
- [components/ws-manager-mk2/controllers/timeout_controller.go](components/ws-manager-mk2/controllers/timeout_controller.go)
- [components/ws-manager-mk2/controllers/timeout_controller_test.go](components/ws-manager-mk2/controllers/timeout_controller_test.go)
- [components/ws-manager-mk2/controllers/workspace_controller.go](components/ws-manager-mk2/controllers/workspace_controller.go)
- [components/ws-manager-mk2/controllers/workspace_controller_test.go](components/ws-manager-mk2/controllers/workspace_controller_test.go)
- [components/ws-manager-mk2/example-config.json](components/ws-manager-mk2/example-config.json)
- [components/ws-manager-mk2/go.mod](components/ws-manager-mk2/go.mod)
- [components/ws-manager-mk2/go.sum](components/ws-manager-mk2/go.sum)
- [components/ws-manager-mk2/main.go](components/ws-manager-mk2/main.go)
- [components/ws-manager-mk2/pkg/constants/constants.go](components/ws-manager-mk2/pkg/constants/constants.go)
- [components/ws-manager-mk2/service/manager.go](components/ws-manager-mk2/service/manager.go)
- [install/installer/pkg/components/ws-manager-mk2/configmap.go](install/installer/pkg/components/ws-manager-mk2/configmap.go)
- [install/installer/pkg/components/ws-manager-mk2/deployment.go](install/installer/pkg/components/ws-manager-mk2/deployment.go)
- [test/tests/components/ws-manager/maintenence_test.go](test/tests/components/ws-manager/maintenence_test.go)

</details>



## Purpose and Scope

This document describes Gitpod's Workspace Management system, which is responsible for the lifecycle of development workspaces from creation to deletion. It covers how workspaces are created, initialized, monitored, and terminated, as well as the components responsible for these operations. The system includes Custom Resource Definitions (CRDs), controllers, services, and processes that together enable the creation and management of cloud development environments.

For content management within workspaces, see [Content System](#4).
For IDE integration with workspaces, see [IDE Integration](#6).

## System Architecture

Workspace Management in Gitpod follows a Kubernetes-native design pattern, leveraging custom controllers, CRDs, and various interconnected services.

```mermaid
flowchart TB
    Client["Client"]
    WSMService["WorkspaceManagerServer"]
    K8sAPI["Kubernetes API"]
    WSReconciler["WorkspaceReconciler"]
    WSDaemon["WorkspaceDaemon"]
    Supervisor["Supervisor"]
    
    Client --"1. StartWorkspace"--> WSMService
    WSMService --"2. Create Workspace CR"--> K8sAPI
    K8sAPI --"3. Watch Events"--> WSReconciler
    WSReconciler --"4. Create Pod"--> K8sAPI
    WSReconciler --"5. Init Workspace"--> WSDaemon
    WSDaemon --"6. Manage Content"--> Supervisor
    Supervisor --"7. Start IDE/Terminal"--> Supervisor
    Supervisor --"8. Status Updates"--> WSDaemon
    WSDaemon --"9. Status Updates"--> WSReconciler
    WSReconciler --"10. Update Workspace CR"--> K8sAPI
    K8sAPI --"11. Watch Events"--> WSMService
    WSMService --"12. Status Updates"--> Client
```

Sources: [components/ws-manager-mk2/controllers/workspace_controller.go](), [components/ws-manager-mk2/service/manager.go](), [components/supervisor/pkg/supervisor/supervisor.go](), [components/ws-daemon/pkg/controller/workspace_controller.go]()

### Key Components

#### Workspace Custom Resource Definition (CRD)
Defines the Kubernetes resource representing a workspace, storing its specification and current status.

#### WorkspaceReconciler
Kubernetes controller that reconciles Workspace CRs, creating pods and managing their lifecycle.

#### WorkspaceManagerServer
gRPC service providing APIs for workspace management operations (start, stop, describe, etc.).

#### Supervisor
Process running inside each workspace container that manages the workspace's internal operations.

#### Workspace Daemon (ws-daemon)
Node-level daemon handling workspace content operations like initialization and backup.

## Workspace Lifecycle

Workspaces follow a well-defined lifecycle with distinct phases and tracked conditions.

```mermaid
stateDiagram-v2
    [*] --> Pending: CreateWorkspace
    Pending --> Creating: Pod Scheduled
    Creating --> Initializing: Images Pulled
    Initializing --> Running: Content Ready & IDE Ready
    Running --> Stopping: StopWorkspace/Timeout
    Stopping --> Stopped: Backup Complete
    Stopped --> [*]: Garbage Collection
    
    Creating --> Failed: Image Pull Error
    Initializing --> Failed: Init Error
    Running --> Failed: Runtime Error
    
    note right of Pending: "WorkspaceReconciler creates Pod"
    note right of Creating: "containerd pulls images"
    note right of Initializing: "Supervisor initializes content"
    note right of Running: "Workspace is active"
    note right of Stopping: "ws-daemon backs up content"
    note right of Stopped: "WorkspaceReconciler removes finalizers"
```

Sources: [components/ws-manager-api/go/crd/v1/workspace_types.go:497-509](), [components/ws-manager-mk2/controllers/status.go]()

### Workspace Phases

Workspaces transition through these phases, defined in the workspace CRD:

| Phase | Description |
|-------|-------------|
| `Pending` | Workspace pod is being scheduled |
| `Creating` | Container images are being pulled |
| `Initializing` | Content initialization and IDE startup |
| `Running` | Workspace is operational |
| `Stopping` | Workspace is shutting down, content backup in progress |
| `Stopped` | Workspace has been terminated |

### Workspace Conditions

Conditions track various states and events throughout a workspace's lifecycle:

| Condition | Description |
|-----------|-------------|
| `ContentReady` | Content initialization completed |
| `EverReady` | Workspace has reached the Ready state at least once |
| `Deployed` | Workspace pod is currently deployed |
| `Failed` | Workspace has failed |
| `Timeout` | Workspace has timed out |
| `FirstUserActivity` | First user activity recorded |
| `Closed` | Workspace tab was closed |
| `StoppedByRequest` | Workspace was explicitly stopped |
| `BackupComplete` | Content backup completed successfully |
| `BackupFailure` | Content backup failed |
| `NodeDisappeared` | Node running the workspace disappeared |
| `PodRejected` | Workspace pod was rejected by the node |
| `ContainerRunning` | Workspace container is running |

Sources: [components/ws-manager-api/go/crd/v1/workspace_types.go:268-333](), [components/ws-manager-mk2/controllers/status.go:136-247]()

## Workspace Custom Resource

The Workspace CR defines the specification and tracks the status of each workspace:

```mermaid
classDiagram
    class Workspace {
        +WorkspaceSpec spec
        +WorkspaceStatus status
    }
    
    class WorkspaceSpec {
        +Ownership ownership
        +WorkspaceType type
        +String class
        +WorkspaceImages image
        +byte[] initializer
        +String workspaceLocation
        +GitSpec git
        +TimeoutSpec timeout
        +AdmissionSpec admission
        +PortSpec[] ports
        +String SSHGatewayCAPublicKey
    }
    
    class WorkspaceStatus {
        +int podStarts
        +int podRecreated
        +String url
        +String ownerToken
        +WorkspacePhase phase
        +Condition[] conditions
        +WorkspaceRuntimeStatus runtime
        +StorageStatus storage
        +Time lastActivity
    }
    
    class Ownership {
        +String owner
        +String workspaceID
        +String team
    }
    
    Workspace *-- WorkspaceSpec
    Workspace *-- WorkspaceStatus
    WorkspaceSpec *-- Ownership
```

Sources: [components/ws-manager-api/go/crd/v1/workspace_types.go:28-500]()

### WorkspaceSpec Highlights

- `type`: Regular, Prebuild, or ImageBuild
- `class`: Resource class (CPU, memory, storage)
- `image`: Workspace and IDE images
- `initializer`: Serialized content initializer configuration
- `timeout`: Idle timeout configuration
- `ports`: Port forwarding configurations

### WorkspaceStatus Highlights

- `phase`: Current lifecycle phase
- `conditions`: Various condition flags
- `runtime`: Information about the running workspace (node, pod name, etc.)
- `url`: The URL to access the workspace
- `lastActivity`: Timestamp of last workspace activity

## WorkspaceReconciler

The Workspace Controller reconciles Workspace resources, ensuring the actual state matches the desired state.

```mermaid
flowchart TB
    Reconcile["Reconcile()"] --> GetWorkspace["Get Workspace"]
    GetWorkspace --> ListPods["listWorkspacePods()"]
    ListPods --> UpdateStatus["updateWorkspaceStatus()"]
    UpdateStatus --> ActOnStatus["actOnStatus()"]
    
    subgraph "ActOnStatus Operations"
        direction TB
        CreatePod["createWorkspacePod()"]
        DeletePod["deleteWorkspacePod()"]
        DeleteSecrets["deleteWorkspaceSecrets()"]
        
        ActOnStatus --> CreatePod
        ActOnStatus --> DeletePod
        ActOnStatus --> DeleteSecrets
    end
    
    subgraph "Pod Creation"
        direction TB
        StartContext["newStartWorkspaceContext()"]
        DefinitePod["createDefiniteWorkspacePod()"]
        CombineTemplates["combineDefiniteWorkspacePodWithTemplate()"]
        
        CreatePod --> StartContext
        CreatePod --> DefinitePod
        CreatePod --> CombineTemplates
    end
```

Sources: [components/ws-manager-mk2/controllers/workspace_controller.go:99-167](), [components/ws-manager-mk2/controllers/workspace_controller.go:182-380]()

Key responsibilities:
- Creating workspace pods based on specifications
- Updating workspace status based on pod status
- Handling workspace failures and recreating pods if necessary
- Managing workspace timeouts
- Cleaning up resources when workspaces are stopped

### Status Management

The controller updates workspace status based on pod state, content readiness, and IDE readiness:

```go
func (r *WorkspaceReconciler) updateWorkspaceStatus(ctx context.Context, workspace *workspacev1.Workspace, pods *corev1.PodList, cfg *config.Configuration) (err error) {
    // Update status based on pod phase, content initialization, IDE readiness, etc.
    // Set appropriate conditions based on state
}
```

Sources: [components/ws-manager-mk2/controllers/status.go:52-277]()

## WorkspaceManagerServer

The Workspace Manager Service provides gRPC APIs for managing workspaces:

```mermaid
classDiagram
    class WorkspaceManagerServer {
        +StartWorkspace(req StartWorkspaceRequest) StartWorkspaceResponse
        +StopWorkspace(req StopWorkspaceRequest) StopWorkspaceResponse
        +GetWorkspaces(req GetWorkspacesRequest) GetWorkspacesResponse
        +DescribeWorkspace(req DescribeWorkspaceRequest) DescribeWorkspaceResponse
        +MarkActive(req MarkActiveRequest) MarkActiveResponse
        +Subscribe(req SubscribeRequest) stream SubscribeResponse
        +SetTimeout(req SetTimeoutRequest) SetTimeoutResponse
        +ControlPort(req ControlPortRequest) ControlPortResponse
        +OnWorkspaceReconcile(ws *Workspace)
    }
```

Sources: [components/ws-manager-mk2/service/manager.go:72-90](), [components/ws-manager-api/core.proto]()

### StartWorkspace

Creates a new workspace based on the request parameters:

```go
func (wsm *WorkspaceManagerServer) StartWorkspace(ctx context.Context, req *wsmanapi.StartWorkspaceRequest) (resp *wsmanapi.StartWorkspaceResponse, err error) {
    // Create workspace CR with appropriate spec
    // Wait for workspace URL to be available
    // Return workspace URL and owner token
}
```

Sources: [components/ws-manager-mk2/service/manager.go:105-339]()

### StopWorkspace

Stops a running workspace:

```go
func (wsm *WorkspaceManagerServer) StopWorkspace(ctx context.Context, req *wsmanapi.StopWorkspaceRequest) (res *wsmanapi.StopWorkspaceResponse, err error) {
    // Set StoppedByRequest condition with grace period
    // Return success response
}
```

Sources: [components/ws-manager-mk2/service/manager.go:400-434]()

## Supervisor

The Supervisor runs inside each workspace container and manages its operations:

```mermaid
flowchart TB
    Run["Run()"] --> ContentInit["startContentInit()"]
    Run --> IDEWatch["startAndWatchIDE()"]
    Run --> API["startAPIEndpoint()"]
    Run --> SSH["startSSHServer()"]
    
    subgraph "Services"
        direction TB
        StatusSvc["statusService"]
        TerminalSvc["terminalService"]
        PortSvc["portService"]
        ControlSvc["controlService"]
        TokenSvc["tokenService"]
        
        API --> StatusSvc
        API --> TerminalSvc
        API --> PortSvc
        API --> ControlSvc
        API --> TokenSvc
    end
    
    subgraph "Content Init"
        direction TB
        PrepareInit["prepareInitializer()"]
        InitWorkspace["WorkspaceOperations.InitWorkspace()"]
        
        ContentInit --> PrepareInit
        PrepareInit --> InitWorkspace
    end
```

Sources: [components/supervisor/pkg/supervisor/supervisor.go:162-544]()

Key responsibilities:

1. **Content Initialization**: Initializing workspace content based on the provided initializer (git clone, snapshot, etc.)
   
2. **IDE Management**: Starting and monitoring the IDE process

3. **API Services**: Providing internal APIs for workspace interaction
   - Status service: Reports IDE, content, and port status
   - Terminal service: Provides terminal access
   - Port service: Manages port forwarding
   - Token service: Manages authentication tokens

4. **SSH Access**: Providing SSH access to the workspace

### SSH Server

The Supervisor includes an SSH server for remote access:

```go
func (s *sshServer) listenAndServe() error {
    // Listen on configured port
    // For each connection, launch OpenSSH server process
    // Configure SSH with appropriate keys and environment
}
```

Sources: [components/supervisor/pkg/supervisor/ssh.go:74-88]()

## Workspace Daemon Controller

The Workspace Daemon's controller handles workspace content operations:

```mermaid
flowchart TB
    Reconcile["Reconcile()"] --> GetPhase["Get Workspace Phase"]
    GetPhase -->|"Creating/Initializing"| HandleInit["handleWorkspaceInit()"]
    GetPhase -->|"Running"| HandleRunning["handleWorkspaceRunning()"]
    GetPhase -->|"Stopping"| HandleStop["handleWorkspaceStop()"]
    
    HandleInit --> InitWorkspace["WorkspaceOperations.InitWorkspace()"]
    HandleRunning --> SetupWorkspace["WorkspaceOperations.SetupWorkspace()"]
    HandleStop --> BackupWorkspace["WorkspaceOperations.BackupWorkspace()"]
```

Sources: [components/ws-daemon/pkg/controller/workspace_controller.go:118-147](), [components/ws-daemon/pkg/controller/workspace_controller.go:164-374]()

Key operations:

1. **Workspace Initialization**: Sets up the workspace content based on the initializer
   ```go
   func (wsc *WorkspaceController) handleWorkspaceInit(ctx context.Context, ws *workspacev1.Workspace, req ctrl.Request) (result ctrl.Result, err error) {
       // Prepare initializer
       // Initialize workspace content
       // Update workspace status
   }
   ```

2. **Workspace Setup**: Configures the workspace environment when it's running
   ```go
   func (wsc *WorkspaceController) handleWorkspaceRunning(ctx context.Context, ws *workspacev1.Workspace, req ctrl.Request) (result ctrl.Result, err error) {
       // Get image info
       // Set up workspace environment
   }
   ```

3. **Workspace Backup**: Backs up workspace content when it's stopping
   ```go
   func (wsc *WorkspaceController) handleWorkspaceStop(ctx context.Context, ws *workspacev1.Workspace, req ctrl.Request) (result ctrl.Result, err error) {
       // Check if backup is needed
       // Back up workspace content
       // Update workspace status
   }
   ```

Sources: [components/ws-daemon/pkg/controller/workspace_operations.go]()

## Metrics and Monitoring

Workspace management metrics are collected to monitor system performance:

| Metric | Description |
|--------|-------------|
| `workspace_startup_seconds` | Time taken for workspace to start |
| `workspace_pending_seconds` | Time spent in Pending phase |
| `workspace_creating_seconds` | Time spent in Creating phase |
| `workspace_starts_failure_total` | Count of workspace start failures |
| `workspace_failure_total` | Count of workspace failures |
| `workspace_stops_total` | Count of workspace stops by reason |
| `workspace_backups_total` | Count of workspace backups |
| `workspace_backups_failure_total` | Count of backup failures |
| `workspace_restores_total` | Count of workspace content restores |
| `workspace_restores_failure_total` | Count of restore failures |

Sources: [components/ws-manager-mk2/controllers/metrics.go:26-39]()

## Configuration

Workspace management is configured through settings defined in the Configuration struct:

```go
// Configuration configures the ws-manager configuration
type Configuration struct {
    // Namespace is the kubernetes namespace the workspace manager operates in
    Namespace string `json:"namespace"`
    // SecretsNamespace is the kubernetes namespace which contains workspace secrets
    SecretsNamespace string `json:"secretsNamespace"`
    // WorkspaceURLTemplate is a Go template for workspace URLs
    WorkspaceURLTemplate string `json:"urlTemplate"`
    // WorkspacePortURLTemplate is a Go template for workspace port URLs
    WorkspacePortURLTemplate string `json:"portUrlTemplate"`
    // WorkspaceHostPath is the path on the node where workspace data resides
    WorkspaceHostPath string `json:"workspaceHostPath"`
    // TimeoutSettings configure workspace timeouts
    Timeouts WorkspaceTimeoutConfiguration `json:"timeouts"`
    // WorkspaceClasses defines the available resource classes
    WorkspaceClasses map[string]WorkspaceClass `json:"workspaceClasses"`
    // ... many other configuration settings
}
```

Sources: [components/ws-manager-api/go/config/config.go:77-111]()

## Workspace Types and Classes

Workspaces can be created with different types and resource classes:

### Workspace Types

| Type | Description |
|------|-------------|
| `Regular` | Standard interactive workspace |
| `Prebuild` | Workspace for prebuilding content |
| `ImageBuild` | Workspace for building container images |

Sources: [components/ws-manager-api/go/crd/v1/workspace_types.go:84-87]()

### Workspace Classes

Workspaces can be created with different resource classes, defined in configuration:

| Class | Description |
|-------|-------------|
| `g1-standard` | Default class with balanced resources |
| `g1-large` | Class with more CPU and memory |
| `g1-xlarge` | Class with maximum resources |

Each class defines:
- CPU limits and requests
- Memory limits and requests
- Storage quota
- Container configuration templates

Sources: [components/ws-manager-api/go/config/config.go:30-31](), [install/installer/pkg/components/ws-manager-mk2/configmap.go]()

---

# Page: Workspace Manager Service

# Workspace Manager Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/ws-manager-api/core.proto](components/ws-manager-api/core.proto)
- [components/ws-manager-api/go/core.pb.go](components/ws-manager-api/go/core.pb.go)
- [components/ws-manager-api/go/core_grpc.pb.go](components/ws-manager-api/go/core_grpc.pb.go)
- [components/ws-manager-api/go/mock/mock.go](components/ws-manager-api/go/mock/mock.go)
- [components/ws-manager-api/typescript/src/core_grpc_pb.d.ts](components/ws-manager-api/typescript/src/core_grpc_pb.d.ts)
- [components/ws-manager-api/typescript/src/core_grpc_pb.js](components/ws-manager-api/typescript/src/core_grpc_pb.js)
- [components/ws-manager-api/typescript/src/core_pb.d.ts](components/ws-manager-api/typescript/src/core_pb.d.ts)
- [components/ws-manager-api/typescript/src/core_pb.js](components/ws-manager-api/typescript/src/core_pb.js)
- [components/ws-manager-api/typescript/src/promisified-client.ts](components/ws-manager-api/typescript/src/promisified-client.ts)

</details>



The Workspace Manager Service is a central gRPC-based API in Gitpod's backend, responsible for managing the full lifecycle of workspaces within a Kubernetes cluster. It provides a set of RPCs for creating, monitoring, controlling, and terminating workspaces, and acts as the main abstraction layer between higher-level Gitpod services and the underlying Kubernetes resources.

For details on the Kubernetes reconciliation logic, see page 3.2 (Workspace Controller).

## System Context and Code Mapping

The Workspace Manager Service is defined by the `WorkspaceManager` gRPC service in `core.proto`. Its implementation is typically found in the `ws-manager` component, and it is consumed by higher-level orchestrators such as `GitpodServerImpl`.

### System-to-Code Mapping Diagram

**Diagram: Workspace Manager Service in System and Code**

```mermaid
flowchart TB
    subgraph "Gitpod Backend"
        GitpodServerImpl["GitpodServerImpl (server-side orchestrator)"]
        WorkspaceStarter["WorkspaceStarter"]
    end

    subgraph "Workspace Manager API"
        WorkspaceManagerService["WorkspaceManager (gRPC service, core.proto)"]
        WorkspaceManagerClient["WorkspaceManagerClient (core_grpc.pb.go)"]
        PromisifiedClient["PromisifiedWorkspaceManagerClient (promisified-client.ts)"]
    end

    subgraph "Kubernetes Integration"
        WorkspaceController["Workspace Controller (see page 3.2)"]
        K8sAPI["Kubernetes API"]
    end

    GitpodServerImpl --> WorkspaceStarter
    WorkspaceStarter --> WorkspaceManagerClient
    WorkspaceManagerClient --> WorkspaceManagerService
    WorkspaceManagerService --> WorkspaceController
    WorkspaceController --> K8sAPI
```

Sources: [components/ws-manager-api/core.proto:11-53](), [components/ws-manager-api/go/core_grpc.pb.go:25-56](), [components/ws-manager-api/typescript/src/promisified-client.ts:105-442]()


## gRPC API Surface

The `WorkspaceManager` gRPC service defines the API surface for workspace lifecycle management. The service and its methods are defined in [components/ws-manager-api/core.proto:11-53](). The generated client and server interfaces are in [components/ws-manager-api/go/core_grpc.pb.go:25-56]() and [components/ws-manager-api/typescript/src/core_grpc_pb.d.ts:19-269]().

### Core RPC Methods

| Method                | Purpose                                              | Request Type                | Response Type                |
|-----------------------|-----------------------------------------------------|-----------------------------|------------------------------|
| GetWorkspaces         | List running workspaces (with optional filters)      | GetWorkspacesRequest        | GetWorkspacesResponse        |
| StartWorkspace        | Start a new workspace in the cluster                 | StartWorkspaceRequest       | StartWorkspaceResponse       |
| StopWorkspace         | Stop a running workspace                             | StopWorkspaceRequest        | StopWorkspaceResponse        |
| DescribeWorkspace     | Get detailed status of a workspace                   | DescribeWorkspaceRequest    | DescribeWorkspaceResponse    |
| Subscribe             | Stream workspace status updates                      | SubscribeRequest            | Stream\<SubscribeResponse>   |
| MarkActive            | Mark a workspace as active (prevent timeout)         | MarkActiveRequest           | MarkActiveResponse           |

### Additional/Advanced RPC Methods

| Method                | Purpose                                              | Request Type                | Response Type                |
|-----------------------|-----------------------------------------------------|-----------------------------|------------------------------|
| SetTimeout            | Change timeout duration for a workspace              | SetTimeoutRequest           | SetTimeoutResponse           |
| ControlPort           | Manage port exposure for a workspace                 | ControlPortRequest          | ControlPortResponse          |
| TakeSnapshot          | Create a snapshot of workspace content               | TakeSnapshotRequest         | TakeSnapshotResponse         |
| BackupWorkspace       | Create a backup of a workspace                       | BackupWorkspaceRequest      | BackupWorkspaceResponse      |
| ControlAdmission      | Control workspace access (owner/everyone)            | ControlAdmissionRequest     | ControlAdmissionResponse     |
| DeleteVolumeSnapshot  | Delete a volume snapshot                             | DeleteVolumeSnapshotRequest | DeleteVolumeSnapshotResponse |
| UpdateSSHKey          | Update SSH keys for a workspace                      | UpdateSSHKeyRequest         | UpdateSSHKeyResponse         |
| DescribeCluster       | Get information about the cluster                    | DescribeClusterRequest      | DescribeClusterResponse      |

**Diagram: WorkspaceManager gRPC Service and Code Entities**

```mermaid
classDiagram
    class WorkspaceManager {
        +GetWorkspaces()
        +StartWorkspace()
        +StopWorkspace()
        +DescribeWorkspace()
        +Subscribe()
        +MarkActive()
        +SetTimeout()
        +ControlPort()
        +TakeSnapshot()
        +BackupWorkspace()
        +ControlAdmission()
        +DeleteVolumeSnapshot()
        +UpdateSSHKey()
        +DescribeCluster()
    }
    WorkspaceManager <|.. WorkspaceManagerClient
    WorkspaceManager <|.. PromisifiedWorkspaceManagerClient
```

Sources: [components/ws-manager-api/core.proto:11-53](), [components/ws-manager-api/go/core_grpc.pb.go:25-56](), [components/ws-manager-api/typescript/src/promisified-client.ts:105-442]()


## Workspace Lifecycle and Phases

The Workspace Manager Service models the workspace lifecycle as a set of well-defined phases, reported via the `WorkspacePhase` enum and the `WorkspaceStatus` structure.

### Workspace Lifecycle Phases

**Diagram: WorkspacePhase State Machine**

```mermaid
stateDiagram-v2
    [*] --> "PENDING": "StartWorkspace"
    "PENDING" --> "CREATING": "Cluster resources allocated"
    "CREATING" --> "INITIALIZING": "Container images pulled"
    "INITIALIZING" --> "RUNNING": "Workspace initialized"
    "RUNNING" --> "STOPPING": "StopWorkspace"
    "STOPPING" --> "STOPPED": "Resources cleaned up"
    "STOPPED" --> [*]

    "RUNNING" --> "INTERRUPTED": "Container issues"
    "INTERRUPTED" --> "RUNNING": "Recovery"
    "INTERRUPTED" --> "STOPPING": "Unable to recover"

    state "ErrorStates" as error
    "PENDING" --> error: "Resource allocation failed"
    "CREATING" --> error: "Image pull failed"
    "INITIALIZING" --> error: "Init failed"

    note right of "PENDING": "Waiting for cluster resources"
    note right of "CREATING": "Downloading container images"
    note right of "INITIALIZING": "Running initializers (Git clone, etc.)"
    note right of "RUNNING": "Workspace is operational"
    note right of "INTERRUPTED": "Temporary unavailability"
    note right of "STOPPING": "Cleanup in progress"
    note right of "STOPPED": "Workspace terminated normally"
```

Sources: [components/ws-manager-api/core.proto:481-513]()


## Data Model and Key Structures

The Workspace Manager Service uses several protocol buffer messages to represent workspaces, their configuration, and their status.

### Main Data Structures

- **WorkspaceStatus**: Represents the current state and metadata of a workspace.
- **WorkspaceSpec**: Describes the runtime configuration of a workspace.
- **WorkspaceMetadata**: Contains identifying and descriptive metadata.
- **WorkspaceConditions**: Encodes detailed state and error information.

**Diagram: Workspace Data Model (Proto Entities)**

```mermaid
classDiagram
    class "WorkspaceStatus" {
        string id
        uint64 status_version
        WorkspaceMetadata metadata
        WorkspaceSpec spec
        WorkspacePhase phase
        WorkspaceConditions conditions
        string message
        GitStatus repo
        WorkspaceRuntimeInfo runtime
        WorkspaceAuthentication auth
        InitializerMetrics initializer_metrics
    }

    class "WorkspaceSpec" {
        string workspace_image
        bool headless
        string url
        PortSpec[] exposed_ports
        WorkspaceType type
        string timeout
        IDEImage ide_image
        string class
        string closed_timeout
        string[] ide_image_layers
    }

    class "WorkspaceMetadata" {
        string owner
        string meta_id
        Timestamp started_at
        map<string, string> annotations
        optional string team
        // ... other fields
    }

    class "WorkspaceConditions" {
        string failed
        string timeout
        WorkspaceConditionBool pulling_images
        string snapshot
        WorkspaceConditionBool final_backup_complete
        WorkspaceConditionBool deployed
        WorkspaceConditionBool network_not_ready
        Timestamp first_user_activity
        string headless_task_failed
        WorkspaceConditionBool stopped_by_request
        VolumeSnapshotInfo volume_snapshot
        WorkspaceConditionBool aborted
    }

    "WorkspaceStatus" *-- "WorkspaceMetadata"
    "WorkspaceStatus" *-- "WorkspaceSpec"
    "WorkspaceStatus" *-- "WorkspaceConditions"
```

Sources: [components/ws-manager-api/core.proto:288-328](), [components/ws-manager-api/core.proto:342-378](), [components/ws-manager-api/core.proto:515-557](), [components/ws-manager-api/core.proto:426-468]()


## Workspace Creation and Status Flow

Starting a workspace is a multi-step process involving several components and state transitions.

**Diagram: StartWorkspace Flow (Code and System Entities)**

```mermaid
sequenceDiagram
    participant "GitpodServerImpl" as "GitpodServerImpl"
    participant "WorkspaceStarter"
    participant "WorkspaceManagerClient"
    participant "WorkspaceManager (gRPC)"
    participant "Workspace Controller"
    participant "Kubernetes API"
    participant "Workspace Pod"

    "GitpodServerImpl"->>"WorkspaceStarter": "StartWorkspace"
    "WorkspaceStarter"->>"WorkspaceManagerClient": "StartWorkspaceRequest"
    "WorkspaceManagerClient"->>"WorkspaceManager (gRPC)": "StartWorkspace"
    "WorkspaceManager (gRPC)"->>"Workspace Controller": "Create Workspace CR"
    "Workspace Controller"->>"Kubernetes API": "Create Pod, Services, etc."
    "Kubernetes API"->>"Workspace Pod": "Pod scheduled and started"
    "WorkspaceManager (gRPC)"-->>"WorkspaceManagerClient": "StartWorkspaceResponse (URL, tokens)"
    "WorkspaceManagerClient"->>"WorkspaceStarter": "Response"
    "WorkspaceStarter"->>"GitpodServerImpl": "WorkspaceCreationResult"
```

Key steps:

1. `StartWorkspaceRequest` is sent to the Workspace Manager.
2. Workspace Manager creates a Kubernetes Custom Resource (CR) for the workspace.
3. The Workspace Controller reconciles the CR, creating the necessary Kubernetes resources.
4. The workspace transitions through its lifecycle phases.
5. The Workspace Manager returns the workspace URL and authentication tokens.

Sources: [components/ws-manager-api/core.proto:81-103](), [components/ws-manager-api/core.proto:105-111](), [components/ws-manager-api/go/core_grpc.pb.go:76-83]()


## Monitoring, Controlling, and Stopping Workspaces

After a workspace is started, clients can monitor its status, control its behavior, and eventually stop it using the Workspace Manager Service API.

### Status Monitoring

- The `Subscribe` RPC provides a streaming interface for workspace status updates.
- Clients can filter subscriptions using `MetadataFilter` to receive updates for specific workspaces.

**Diagram: Subscribe Streaming Flow**

```mermaid
sequenceDiagram
    participant "Client"
    participant "WorkspaceManager (gRPC)"

    "Client"->>"WorkspaceManager (gRPC)": "SubscribeRequest"
    loop "Status Updates"
        "WorkspaceManager (gRPC)"-->>"Client": "SubscribeResponse (WorkspaceStatus)"
    end
```

Sources: [components/ws-manager-api/core.proto:145-158](), [components/ws-manager-api/go/core_grpc.pb.go:112-125]()

### Workspace Control Methods

- `MarkActive`: Prevents workspace timeout by marking it as in use.
- `SetTimeout`: Changes the timeout duration for a workspace.
- `ControlPort`: Manages the exposure of network ports.
- `ControlAdmission`: Controls workspace access (owner-only or everyone).
- `TakeSnapshot`: Creates a snapshot of workspace content.
- `UpdateSSHKey`: Updates SSH keys for workspace access.

Sources: [components/ws-manager-api/core.proto:160-170](), [components/ws-manager-api/core.proto:195-208](), [components/ws-manager-api/core.proto:226-235](), [components/ws-manager-api/core.proto:210-223](), [components/ws-manager-api/core.proto:277-286]()

### Stopping Workspaces

- The `StopWorkspace` RPC terminates a running workspace.
- The `StopWorkspacePolicy` enum controls shutdown behavior:
    - `NORMALLY`: Graceful shutdown
    - `IMMEDIATELY`: Fast termination
    - `ABORT`: Forceful termination

Sources: [components/ws-manager-api/core.proto:122-126](), [components/ws-manager-api/go/core_grpc.pb.go:85-92]()


## Kubernetes Integration

The Workspace Manager Service translates high-level workspace operations into Kubernetes resources using a custom resource definition (CRD) and a controller.

**Diagram: Workspace Manager to Kubernetes Resource Flow**

```mermaid
flowchart LR
    subgraph "WorkspaceManager (gRPC Service)"
        API["WorkspaceManager (core.proto)"]
        Implementation["Service Implementation"]
        K8sClient["Kubernetes Client"]
    end

    subgraph "Kubernetes Cluster"
        WorkspaceCRD["Workspace CRD"]
        WorkspaceController["Workspace Controller"]
        K8sResources["Kubernetes Resources (Pods, Services, PVs, etc.)"]
    end

    API --> Implementation
    Implementation --> K8sClient
    K8sClient --> WorkspaceCRD
    WorkspaceCRD --> WorkspaceController
    WorkspaceController --> K8sResources

    K8sResources -->|"Status Updates"| WorkspaceController
    WorkspaceController -->|"CR Status"| WorkspaceCRD
    WorkspaceCRD -->|"Watch"| K8sClient
```

- Workspaces are represented as Kubernetes custom resources (CRDs).
- The Workspace Controller (see page 3.2) watches and reconciles these CRs.
- For each workspace, the controller creates and manages Pods, Services, PersistentVolumes, and other resources.

Sources: [components/ws-manager-api/core.proto:11-53]()


## Error Reporting and Workspace Conditions

The `WorkspaceConditions` message provides detailed state and error information for each workspace, including:

- `failed`: Reason for workspace failure
- `timeout`: Reason for workspace timeout
- `pulling_images`: Status of image pulling
- `deployed`: Whether the workspace is deployed
- `network_not_ready`: Network connectivity issues
- `headless_task_failed`: Failure in headless workspaces
- `stopped_by_request`: Whether the workspace was explicitly stopped
- `aborted`: Whether the workspace was forcefully aborted

This structure allows clients to programmatically inspect and react to workspace issues.

Sources: [components/ws-manager-api/core.proto:426-468]()


## Workspace Types and Feature Flags

The Workspace Manager Service supports multiple workspace types and feature flags, which affect how workspaces are managed and provisioned.

### Workspace Types (`WorkspaceType` enum)

- `REGULAR`: Standard user-facing workspaces
- `PREBUILD`: Workspaces used for pre-building content
- `IMAGEBUILD`: Workspaces for building workspace images

### Feature Flags (`WorkspaceFeatureFlag` enum)

- `WORKSPACE_CONNECTION_LIMITING`: Enable network connection rate limiting
- `WORKSPACE_PSI`: Enable pressure stall information
- `SSH_CA`: Enable SSH certificate authority

These enums are defined in the protocol buffer specification and are used in workspace configuration and status reporting.

Sources: [components/ws-manager-api/core.proto:463-486](), [components/ws-manager-api/core.proto:406-433]()


## Summary

The Workspace Manager Service is a critical component in Gitpod's architecture, responsible for translating high-level workspace operations into Kubernetes resources and managing the workspace lifecycle. It provides a comprehensive API for creating, monitoring, controlling, and stopping workspaces, making it the primary interface between Gitpod's server components and the Kubernetes infrastructure that runs the actual workspaces.

---

# Page: Workspace Controller (ws-manager-mk2)

# Workspace Controller (ws-manager-mk2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/common-go/kubernetes/kubernetes.go](components/common-go/kubernetes/kubernetes.go)
- [components/common-go/watch/file.go](components/common-go/watch/file.go)
- [components/ws-daemon/pkg/container/container.go](components/ws-daemon/pkg/container/container.go)
- [components/ws-daemon/pkg/controller/mock.go](components/ws-daemon/pkg/controller/mock.go)
- [components/ws-daemon/pkg/controller/snapshot_controller.go](components/ws-daemon/pkg/controller/snapshot_controller.go)
- [components/ws-daemon/pkg/controller/workspace_controller.go](components/ws-daemon/pkg/controller/workspace_controller.go)
- [components/ws-daemon/pkg/controller/workspace_operations.go](components/ws-daemon/pkg/controller/workspace_operations.go)
- [components/ws-daemon/pkg/controller/workspace_provider.go](components/ws-daemon/pkg/controller/workspace_provider.go)
- [components/ws-daemon/pkg/daemon/markunmount.go](components/ws-daemon/pkg/daemon/markunmount.go)
- [components/ws-daemon/pkg/netlimit/config.go](components/ws-daemon/pkg/netlimit/config.go)
- [components/ws-daemon/pkg/netlimit/netlimit.go](components/ws-daemon/pkg/netlimit/netlimit.go)
- [components/ws-manager-api/README.md](components/ws-manager-api/README.md)
- [components/ws-manager-api/go/config/config.go](components/ws-manager-api/go/config/config.go)
- [components/ws-manager-api/go/crd/v1/workspace_types.go](components/ws-manager-api/go/crd/v1/workspace_types.go)
- [components/ws-manager-api/go/crd/v1/zz_generated.deepcopy.go](components/ws-manager-api/go/crd/v1/zz_generated.deepcopy.go)
- [components/ws-manager-mk2/BUILD.yaml](components/ws-manager-mk2/BUILD.yaml)
- [components/ws-manager-mk2/Makefile](components/ws-manager-mk2/Makefile)
- [components/ws-manager-mk2/cmd/sample-workspace/main.go](components/ws-manager-mk2/cmd/sample-workspace/main.go)
- [components/ws-manager-mk2/config/crd/bases/workspace.gitpod.io_snapshots.yaml](components/ws-manager-mk2/config/crd/bases/workspace.gitpod.io_snapshots.yaml)
- [components/ws-manager-mk2/config/crd/bases/workspace.gitpod.io_workspaces.yaml](components/ws-manager-mk2/config/crd/bases/workspace.gitpod.io_workspaces.yaml)
- [components/ws-manager-mk2/config/manager/manager.yaml](components/ws-manager-mk2/config/manager/manager.yaml)
- [components/ws-manager-mk2/config/samples/workspace_v1_workspace.yaml](components/ws-manager-mk2/config/samples/workspace_v1_workspace.yaml)
- [components/ws-manager-mk2/config/webhook/manifests.yaml](components/ws-manager-mk2/config/webhook/manifests.yaml)
- [components/ws-manager-mk2/controllers/create.go](components/ws-manager-mk2/controllers/create.go)
- [components/ws-manager-mk2/controllers/maintenance_controller.go](components/ws-manager-mk2/controllers/maintenance_controller.go)
- [components/ws-manager-mk2/controllers/metrics.go](components/ws-manager-mk2/controllers/metrics.go)
- [components/ws-manager-mk2/controllers/status.go](components/ws-manager-mk2/controllers/status.go)
- [components/ws-manager-mk2/controllers/subscriber_controller.go](components/ws-manager-mk2/controllers/subscriber_controller.go)
- [components/ws-manager-mk2/controllers/suite_test.go](components/ws-manager-mk2/controllers/suite_test.go)
- [components/ws-manager-mk2/controllers/timeout_controller.go](components/ws-manager-mk2/controllers/timeout_controller.go)
- [components/ws-manager-mk2/controllers/timeout_controller_test.go](components/ws-manager-mk2/controllers/timeout_controller_test.go)
- [components/ws-manager-mk2/controllers/workspace_controller.go](components/ws-manager-mk2/controllers/workspace_controller.go)
- [components/ws-manager-mk2/controllers/workspace_controller_test.go](components/ws-manager-mk2/controllers/workspace_controller_test.go)
- [components/ws-manager-mk2/example-config.json](components/ws-manager-mk2/example-config.json)
- [components/ws-manager-mk2/go.mod](components/ws-manager-mk2/go.mod)
- [components/ws-manager-mk2/go.sum](components/ws-manager-mk2/go.sum)
- [components/ws-manager-mk2/main.go](components/ws-manager-mk2/main.go)
- [components/ws-manager-mk2/pkg/constants/constants.go](components/ws-manager-mk2/pkg/constants/constants.go)
- [components/ws-manager-mk2/service/manager.go](components/ws-manager-mk2/service/manager.go)
- [install/installer/pkg/components/ws-manager-mk2/configmap.go](install/installer/pkg/components/ws-manager-mk2/configmap.go)
- [install/installer/pkg/components/ws-manager-mk2/deployment.go](install/installer/pkg/components/ws-manager-mk2/deployment.go)
- [test/tests/components/ws-manager/maintenence_test.go](test/tests/components/ws-manager/maintenence_test.go)

</details>



The Workspace Controller (ws-manager-mk2) is a Kubernetes controller that manages the lifecycle of workspace resources in Gitpod. It reconciles the desired state of `Workspace` custom resources with the actual state in the Kubernetes cluster. This includes creating and managing workspace pods, monitoring workspace status, handling initialization and backup operations, managing timeouts, and cleaning up resources when workspaces are stopped.

For information about workspace initialization and content management, see [Workspace Supervisor](#3.3). For information about the gRPC API used to manage workspaces, see [Workspace Manager Service](#3.1).

## Architecture Overview

The Workspace Controller is implemented using the Kubernetes controller-runtime library. It watches for changes to Workspace custom resources and ensures the actual state matches the desired state.

```mermaid
graph TB
    subgraph "Kubernetes Control Plane"
        API["Kubernetes API Server"]
        ETCD["etcd"]
        API --> ETCD
    end

    subgraph "Controller Components"
        WSReconciler["WorkspaceReconciler"]
        TimeoutReconciler["TimeoutReconciler"]
        MaintenanceReconciler["MaintenanceReconciler"]
        SubscriberReconciler["SubscriberReconciler"]
        
        WSReconciler -->|"watches"| API
        TimeoutReconciler -->|"watches"| API
        MaintenanceReconciler -->|"uses"| API
        SubscriberReconciler -->|"watches"| API
        
        WSReconciler -->|"checks"| MaintenanceReconciler
        TimeoutReconciler -->|"checks"| MaintenanceReconciler
    end
    
    subgraph "RPC Interface"
        WSManagerServer["WorkspaceManagerServer"]
        
        WSManagerServer -->|"creates/stops"| API
        SubscriberReconciler -->|"notifies"| WSManagerServer
    end
    
    subgraph "Kubernetes Resources"
        WorkspaceCRD["Workspace CRD"]
        Pods["Workspace Pods"]
        Secrets["Workspace Secrets"]
        Nodes["Kubernetes Nodes"]
        
        WSReconciler -->|"reconciles"| WorkspaceCRD
        WSReconciler -->|"creates/deletes"| Pods
        WSReconciler -->|"manages"| Secrets
        WSReconciler -->|"monitors"| Nodes
    end
    
    subgraph "Node Components"
        WSDaemon["ws-daemon"]
        
        Pods -->|"runs on"| Nodes
        WSDaemon -->|"manages content"| Pods
    end

    Client["External Client"] -->|"start/stop requests"| WSManagerServer
```

Sources:
- [components/ws-manager-mk2/controllers/workspace_controller.go:80-94](components/ws-manager-mk2/controllers/workspace_controller.go:80-94)
- [components/ws-manager-mk2/controllers/timeout_controller.go:55-62](components/ws-manager-mk2/controllers/timeout_controller.go:55-62)
- [components/ws-manager-mk2/main.go:179-228](components/ws-manager-mk2/main.go:179-228)

## Key Components

The Workspace Controller consists of several key components:

### WorkspaceReconciler

The main controller that reconciles Workspace resources. It handles the full lifecycle of a workspace, from creation to deletion. The `WorkspaceReconciler` is responsible for:

- Creating workspace pods based on the Workspace spec
- Monitoring pod status and updating the Workspace status
- Handling workspace failures and timeouts
- Coordinating with ws-daemon for content initialization and backup
- Cleaning up resources when workspaces are stopped

```mermaid
classDiagram
    class WorkspaceReconciler {
        +Client client.Client
        +Scheme *runtime.Scheme
        +Config *config.Configuration
        +metrics *controllerMetrics
        +maintenance maintenance.Maintenance
        +Recorder record.EventRecorder
        +kubeClient kubernetes.Interface
        +Reconcile(ctx context.Context, req ctrl.Request) (ctrl.Result, error)
        -updateWorkspaceStatus(ctx context.Context, workspace *workspacev1.Workspace, pods *corev1.PodList, cfg *config.Configuration) error
        -actOnStatus(ctx context.Context, workspace *workspacev1.Workspace, workspacePods *corev1.PodList) (ctrl.Result, error)
        -createWorkspacePod(sctx *startWorkspaceContext) (*corev1.Pod, error)
        -deleteWorkspacePod(ctx context.Context, pod *corev1.Pod, reason string) (ctrl.Result, error)
        -deleteWorkspaceSecrets(ctx context.Context, ws *workspacev1.Workspace) error
    }
```

### TimeoutReconciler

A separate controller that handles workspace timeouts. It regularly checks workspaces to determine if they have timed out based on their activity status. The `TimeoutReconciler` is responsible for:

- Checking for workspace inactivity timeouts
- Checking for maximum lifetime timeouts
- Checking for closed workspace timeouts
- Setting timeout conditions on workspaces that have timed out

### SubscriberReconciler

Manages notifications about workspace status changes to clients that have subscribed to updates. It watches for workspace changes and notifies subscribers through the WorkspaceManagerServer.

### MaintenanceReconciler

Controls maintenance mode, which can temporarily prevent workspace operations like creation and deletion. This allows for controlled maintenance of the cluster without disrupting running workspaces.

### WorkspaceManagerServer

A gRPC service that provides an API for managing workspaces. It's the interface between external clients and the Workspace Controller. The `WorkspaceManagerServer` implements the `WorkspaceManager` gRPC service and provides methods for:

- Starting workspaces
- Stopping workspaces
- Getting workspace information
- Subscribing to workspace updates
- Marking workspaces as active
- Setting workspace timeouts
- Taking workspace snapshots

Sources:
- [components/ws-manager-mk2/controllers/workspace_controller.go:80-94](components/ws-manager-mk2/controllers/workspace_controller.go:80-94)
- [components/ws-manager-mk2/controllers/timeout_controller.go:55-62](components/ws-manager-mk2/controllers/timeout_controller.go:55-62)
- [components/ws-manager-mk2/main.go:179-228](components/ws-manager-mk2/main.go:179-228)
- [components/ws-manager-mk2/service/manager.go:72-94](components/ws-manager-mk2/service/manager.go:72-94)

## Workspace Lifecycle

Workspaces go through several phases during their lifecycle, which are managed by the controller:

```mermaid
stateDiagram-v2
    [*] --> Pending: Workspace created
    Pending --> Creating: Pod creation in progress
    Creating --> Initializing: Pod running, content initializing
    Initializing --> Running: Content ready, container ready
    Running --> Stopping: Stop requested/timeout/failure
    Stopping --> Stopped: Backup complete
    Stopped --> [*]: Resource cleanup
    
    Pending --> Stopping: Failure
    Creating --> Stopping: Failure
    Initializing --> Stopping: Failure
    Running --> Stopping: Failure
```

| Phase | Description |
| ----- | ----------- |
| Unknown | The workspace state could not be determined |
| Pending | The workspace is waiting for pod creation |
| Creating | The workspace pod is being created (image pulling) |
| Initializing | The workspace content is being initialized |
| Running | The workspace is running and ready for use |
| Stopping | The workspace is being stopped (backup in progress) |
| Stopped | The workspace has been stopped |

The state of a workspace is tracked through a set of conditions in the Workspace status:

| Key Condition | Purpose |
| --------- | ------- |
| Deployed | Indicates if a workspace pod is currently deployed |
| ContentReady | Indicates content initialization is complete |
| EverReady | Indicates the workspace has reached the ready state at least once |
| BackupComplete | Indicates the backup has completed successfully |
| BackupFailure | Contains information about backup failure, if any |
| StoppedByRequest | Indicates the workspace was stopped by a user request |
| Failed | Contains the reason the workspace failed to operate |
| Timeout | Indicates that the workspace has timed out |
| PodRejected | Indicates if the pod was rejected by a Kubernetes node |
| NodeDisappeared | Indicates if the workspace's node disappeared before the workspace was stopped |
| ContainerRunning | Indicates if the workspace container is running |
| FirstUserActivity | Records when the first user activity was detected |
| Closed | Indicates that a workspace is marked as closed (shorter timeout) |
| HeadlessTaskFailed | Indicates that a headless workspace task failed |
| Aborted | Indicates if the workspace was aborted |
| StateWiped | Indicates if all state has been successfully wiped by ws-daemon |

Sources:
- [components/ws-manager-api/go/crd/v1/workspace_types.go:497-509](components/ws-manager-api/go/crd/v1/workspace_types.go:497-509)
- [components/ws-manager-api/go/crd/v1/workspace_types.go:268-335](components/ws-manager-api/go/crd/v1/workspace_types.go:268-335)
- [components/ws-manager-mk2/controllers/status.go:52-275](components/ws-manager-mk2/controllers/status.go:52-275)

## Reconciliation Process

The core of the Workspace Controller is the reconciliation loop, which ensures that the actual state of the workspace matches the desired state. The reconciliation process handles everything from creating workspace pods to backing up content and cleaning up resources.

```mermaid
flowchart TD
    A["Reconcile triggered"] --> B["Fetch Workspace CR"]
    B --> C["List workspace pods"]
    C --> D["Update workspace status"]
    D --> E["Update metrics"]
    E --> F{"Act on status"}
    
    F -->|"No pods"| G{"Check phase"}
    G -->|"Not stopped"| H["Create workspace pod"]
    G -->|"Stopped"| I["Clean up secrets"]
    
    F -->|"Pod exists"| J{"Check conditions"}
    J -->|"Failed"| K["Delete pod"]
    J -->|"Stopped by request"| K
    J -->|"Timed out"| K
    J -->|"Content init failed"| K
    J -->|"Node disappeared"| K
    
    F -->|"Pod being deleted"| L{"Check if disposed"}
    L -->|"Disposal finished"| M["Set phase: Stopped"]
    
    I --> N["Remove finalizer"]
    N --> O["Delete workspace CR"]
    
    H --> P["End reconciliation"]
    K --> P
    M --> P
    O --> P
```

### Key Reconciliation Steps

1. **Fetch the Workspace resource**: The controller retrieves the Workspace custom resource being reconciled.
2. **List workspace pods**: The controller finds pods owned by the workspace.
3. **Update workspace status**: Based on the pod state, the controller updates the workspace status, including phase and conditions.
4. **Update metrics**: The controller records various metrics about the workspace.
5. **Act on status**: The controller takes action based on the workspace status:
   - If no pod exists and the workspace is not stopped, create a pod
   - If a pod exists and the workspace has failed, is timed out, etc., delete the pod
   - If the workspace is stopped, clean up resources

Sources:
- [components/ws-manager-mk2/controllers/workspace_controller.go:108-168](components/ws-manager-mk2/controllers/workspace_controller.go:108-168)
- [components/ws-manager-mk2/controllers/workspace_controller.go:183-381](components/ws-manager-mk2/controllers/workspace_controller.go:183-381)

### Pod Creation

When creating a workspace pod, the controller:

1. Determines the appropriate pod template based on workspace class and type
2. Creates a definite workspace pod with the required configuration:
   - Containers (workspace, IDE)
   - Volumes for workspace data
   - Resource limits based on workspace class
   - Security context
   - Environment variables
3. Applies the template to the pod
4. Creates the pod in the Kubernetes cluster

```mermaid
flowchart TD
    A["createWorkspacePod"] --> B["Get workspace class"]
    B --> C["Load pod template"]
    C --> D["Load type-specific template"]
    D --> E["Combine templates"]
    E --> F["createDefiniteWorkspacePod"]
    
    F --> G["createWorkspaceContainer"]
    F --> H["createWorkspaceVolumes"]
    F --> I["Configure labels & annotations"]
    F --> J["Configure security context"]
    F --> K["Configure node affinity"]
    F --> L["Configure tolerations"]
    
    G --> M["Set resource limits"]
    G --> N["Set environment variables"]
    G --> O["Configure volume mounts"]
    G --> P["Configure probes"]
    
    L --> Q["Return complete pod spec"]
    Q --> R["Apply template"]
    R --> S["Return final pod"]
```

The pod creation process includes several important configurations:

1. **Resource Limits**: Based on the workspace class, the pod gets CPU, memory, and storage limits
2. **Node Affinity**: Ensures pods are scheduled on nodes with the appropriate labels
3. **Security Context**: Configures the security context for the workspace container
4. **Volume Mounts**: Sets up the workspace volume and daemon mount
5. **Probes**: Configures readiness probes to detect when the workspace is ready

Sources:
- [components/ws-manager-mk2/controllers/create.go:71-110](components/ws-manager-mk2/controllers/create.go:71-110)
- [components/ws-manager-mk2/controllers/create.go:248-417](components/ws-manager-mk2/controllers/create.go:248-417)
- [components/ws-manager-mk2/controllers/create.go:419-473](components/ws-manager-mk2/controllers/create.go:419-473)

### Status Management

The controller maintains the status of workspaces by:

1. Monitoring pod state changes
2. Determining the appropriate workspace phase
3. Setting conditions based on events and state
4. Handling special cases like pod rejection and content initialization failures

The status update logic handles:
- Setting the phase based on pod status
- Detecting node disappearance
- Extracting failure information from pods
- Managing workspace conditions

```mermaid
flowchart TD
    A["updateWorkspaceStatus"] --> B["Check pod count"]
    
    B -->|"No pods"| C["Set phase: Pending or Stopped"]
    B -->|"One pod"| D["Update runtime status"]
    B -->|"Multiple pods"| E["Set Failed condition"]
    
    D --> F["Check node disappeared"]
    F --> G["Check pod phase"]
    
    G -->|"Pod pending"| H{"Container creating?"}
    H -->|"Yes"| I["Set phase: Creating"]
    H -->|"No"| J["Set phase: Pending"]
    
    G -->|"Pod running"| K{"Ever ready?"}
    K -->|"Yes"| L["Set phase: Running"]
    K -->|"No"| M{"Content ready & IDE ready?"}
    M -->|"Yes"| N["Set phase: Running"]
    M -->|"No"| O["Set phase: Initializing"]
    
    G -->|"Pod being deleted"| P{"Disposal finished?"}
    P -->|"Yes"| Q["Set phase: Stopped"]
    P -->|"No"| R["Set phase: Stopping"]
    
    G -->|"Pod succeeded/failed"| S{"Headless workspace?"}
    S -->|"Yes"| T["Handle headless completion"]
    S -->|"No"| U["Set phase: Unknown"]
```

Sources:
- [components/ws-manager-mk2/controllers/status.go:52-275](components/ws-manager-mk2/controllers/status.go:52-275)
- [components/ws-manager-mk2/controllers/status.go:332-457](components/ws-manager-mk2/controllers/status.go:332-457)

### Workspace Cleanup and Backup

When a workspace is stopped, the controller:

1. Coordinates with ws-daemon to backup workspace content
2. Deletes the workspace pod
3. Cleans up workspace secrets
4. Removes finalizers and allows the workspace resource to be deleted

```mermaid
flowchart TD
    A["handleWorkspaceStop"] --> B{"Pod rejected?"}
    
    B -->|"Yes"| C["doWipeWorkspace"]
    B -->|"No"| D["doWorkspaceContentBackup"]
    
    C --> E["Check container running"]
    E -->|"Still running"| F["Wait or force kill"]
    E -->|"Not running"| G["Wipe workspace state"]
    G --> H["Set StateWiped condition"]
    
    D --> I["Check content ready"]
    I -->|"Not ready"| J["Skip backup"]
    I -->|"Ready"| K["Check container running"]
    K -->|"Still running"| L["Wait or force kill"]
    K -->|"Not running"| M["BackupWorkspace"]
    
    M -->|"Success"| N["Set BackupComplete condition"]
    M -->|"Failure"| O["Set BackupFailure condition"]
    
    N --> P["DeleteWorkspace"]
    O --> P
    J --> P
    H --> P
```

Sources:
- [components/ws-manager-mk2/controllers/workspace_controller.go:312-381](components/ws-manager-mk2/controllers/workspace_controller.go:312-381)
- [components/ws-daemon/pkg/controller/workspace_controller.go:312-527](components/ws-daemon/pkg/controller/workspace_controller.go:312-527)
- [components/ws-daemon/pkg/controller/workspace_operations.go:133-188](components/ws-daemon/pkg/controller/workspace_operations.go:133-188)

## Workspace Resource

The `Workspace` custom resource is the primary resource managed by the controller. It defines the desired state of a workspace and tracks its current status.

### Workspace Specification

The key fields in the Workspace spec include:

| Field | Description |
| ----- | ----------- |
| Ownership | Owner information (owner ID, workspace ID, team, tenant) |
| Type | Type of workspace (Regular, Prebuild, ImageBuild) |
| Class | Workspace class that determines resources |
| Image | Container images for workspace and IDE |
| Initializer | Content initialization configuration (serialized as bytes) |
| UserEnvVars | User-defined environment variables |
| SysEnvVars | System environment variables |
| WorkspaceLocation | Path to the workspace content |
| Git | Git configuration (username, email) |
| Timeout | Timeout settings (regular, closed, maximum lifetime) |
| Admission | Access control settings (Owner or Everyone) |
| Ports | Exposed ports configuration |
| SshPublicKeys | SSH public keys for workspace access |
| StorageQuota | Disk quota for the workspace in bytes |
| SSHGatewayCAPublicKey | SSH gateway CA public key for SSH access |

Sources:
- [components/ws-manager-api/go/crd/v1/workspace_types.go:28-67](components/ws-manager-api/go/crd/v1/workspace_types.go:28-67)

### Workspace Status

The Workspace status reflects the current state:

| Field | Description |
| ----- | ----------- |
| PodStarts | Number of times the pod has been started |
| PodRecreated | Number of times the pod has been recreated |
| PodDeletionTime | Timestamp when the pod was deleted |
| PodStoppingTime | Timestamp when the pod started stopping |
| URL | URL for accessing the workspace |
| OwnerToken | Token for authentication |
| Phase | Current phase of the workspace |
| Conditions | Array of conditions (content ready, backup complete, etc.) |
| Snapshot | URL of the workspace snapshot (if available) |
| GitStatus | Git status information (branch, commits, etc.) |
| Runtime | Runtime information (node name, pod name, pod IP, host IP) |
| Storage | Storage information (volume name, device, mount path) |
| LastActivity | Timestamp of the last activity |
| ImageInfo | Information about the workspace image |
| InitializerMetrics | Metrics about the initialization process |

Sources:
- [components/ws-manager-api/go/crd/v1/workspace_types.go:217-256](components/ws-manager-api/go/crd/v1/workspace_types.go:217-256)

## Timeout Management

The TimeoutController is a separate controller that handles workspace timeouts. It regularly checks workspaces to determine if they have timed out based on:

1. **Inactivity timeout**: Workspaces are stopped after a period of inactivity
2. **Maximum lifetime**: Workspaces have a maximum allowed lifetime
3. **Closed timeout**: When a workspace is marked as closed, it has a shorter timeout

```mermaid
flowchart TD
    A["TimeoutReconciler.Reconcile"] --> B["Fetch workspace"]
    B --> C{"Maintenance mode?"}
    C -->|"Yes"| D["Skip timeout check"]
    C -->|"No"| E["Check timeouts"]
    
    E --> F{"Workspace phase?"}
    F -->|"Stopped"| G["Skip timeout check"]
    F -->|"Other"| H["Check timeout conditions"]
    
    H --> I{"Headless workspace?"}
    I -->|"Yes"| J["Check headless timeout"]
    I -->|"No"| K["Check regular timeout"]
    
    K --> L{"Closed workspace?"}
    L -->|"Yes"| M["Check closed timeout"]
    L -->|"No"| N["Check activity timeout"]
    
    J --> O{"Timed out?"}
    M --> O
    N --> O
    
    O -->|"Yes"| P["Set timeout condition"]
    O -->|"No"| Q["Continue"]
    
    P --> R["Requeue for next check"]
    Q --> R
    D --> R
    G --> R
```

The timeout configuration is specified in the Workspace spec and can be updated through the API. The TimeoutController periodically reconciles all workspaces to check for timeouts, with a reconcile interval that is half the heartbeat interval to ensure timely detection of timeouts.

Key timeout settings include:

| Timeout | Description |
| ------- | ----------- |
| TotalStartup | Total time a workspace can take until first activity |
| Initialization | Time allowed for the initialization phase |
| RegularWorkspace | Time a regular workspace can be without activity |
| MaxLifetime | Maximum lifetime of a regular workspace |
| HeadlessWorkspace | Maximum runtime for a headless workspace |
| AfterClose | Time a workspace lives after being marked closed |
| ContentFinalization | Time allowed for content backup and cleanup |
| Stopping | Time allowed for a workspace to stop |
| Interrupted | Time a workspace may be interrupted |

Sources:
- [components/ws-manager-mk2/controllers/timeout_controller.go:55-62](components/ws-manager-mk2/controllers/timeout_controller.go:55-62)
- [components/ws-manager-mk2/controllers/timeout_controller.go:66-147](components/ws-manager-mk2/controllers/timeout_controller.go:66-147)
- [components/ws-manager-api/go/config/config.go:162-183](components/ws-manager-api/go/config/config.go:162-183)

## Integration with Other Components

### Workspace Daemon (ws-daemon)

The Workspace Controller coordinates with ws-daemon for:

1. **Content initialization**: When a workspace is started, ws-daemon initializes the workspace content
2. **Content backup**: When a workspace is stopped, ws-daemon backs up the workspace content
3. **Workspace deletion**: ws-daemon cleans up workspace resources on the node
4. **Workspace wiping**: In case of pod rejection, ws-daemon wipes all workspace state

```mermaid
sequenceDiagram
    participant WSController as "Workspace Controller"
    participant K8s as "Kubernetes API"
    participant Pod as "Workspace Pod"
    participant WSDaemon as "ws-daemon"
    
    WSController->>K8s: Create workspace pod
    K8s->>Pod: Schedule pod on node
    Pod->>WSDaemon: Pod scheduled notification
    
    alt Content Initialization
        WSController->>WSDaemon: InitWorkspace
        WSDaemon->>WSDaemon: Run initializer
        WSDaemon->>WSController: Return initialization result
        WSController->>K8s: Update ContentReady condition
    end
    
    alt Workspace Backup
        WSController->>K8s: Mark workspace for stopping
        WSController->>WSDaemon: BackupWorkspace
        WSDaemon->>WSDaemon: Perform backup
        WSDaemon->>WSController: Return backup result
        WSController->>K8s: Update BackupComplete condition
    end
    
    alt Workspace Deletion
        WSController->>WSDaemon: DeleteWorkspace
        WSDaemon->>WSDaemon: Clean up resources
        WSDaemon->>WSController: Return deletion result
    end
    
    alt Pod Rejection
        WSController->>WSDaemon: WipeWorkspace
        WSDaemon->>WSDaemon: Wipe all workspace state
        WSDaemon->>WSController: Return wipe result
        WSController->>K8s: Update StateWiped condition
    end
```

The interaction happens through controller-initiated operations that are executed by ws-daemon on the relevant node. The ws-daemon component implements the `WorkspaceOperations` interface, which provides methods for initializing, backing up, and deleting workspaces.

Sources:
- [components/ws-daemon/pkg/controller/workspace_controller.go:133-188](components/ws-daemon/pkg/controller/workspace_controller.go:133-188)
- [components/ws-daemon/pkg/controller/workspace_controller.go:311-527](components/ws-daemon/pkg/controller/workspace_controller.go:311-527)
- [components/ws-daemon/pkg/controller/workspace_operations.go:66-81](components/ws-daemon/pkg/controller/workspace_operations.go:66-81)

### Workspace Manager API

The Workspace Manager Service (WorkspaceManagerServer) provides a gRPC API for:

1. **Starting workspaces**: Creating new Workspace resources
2. **Stopping workspaces**: Marking workspaces for stopping
3. **Getting workspace information**: Retrieving workspace status
4. **Subscribing to updates**: Receiving real-time workspace status updates
5. **Marking workspaces as active**: Updating the last activity timestamp
6. **Setting timeouts**: Configuring workspace timeouts
7. **Taking snapshots**: Creating snapshots of workspace content
8. **Controlling ports**: Managing exposed ports
9. **Controlling admission**: Changing workspace admission settings
10. **Updating SSH keys**: Managing SSH public keys for workspace access

```mermaid
classDiagram
    class WorkspaceManagerServer {
        +Client client.Client
        +Config *config.Configuration
        +metrics *workspaceMetrics
        +maintenance maintenance.Maintenance
        +subs subscriptions
        +StartWorkspace(ctx context.Context, req *wsmanapi.StartWorkspaceRequest) (*wsmanapi.StartWorkspaceResponse, error)
        +StopWorkspace(ctx context.Context, req *wsmanapi.StopWorkspaceRequest) (*wsmanapi.StopWorkspaceResponse, error)
        +GetWorkspaces(ctx context.Context, req *wsmanapi.GetWorkspacesRequest) (*wsmanapi.GetWorkspacesResponse, error)
        +DescribeWorkspace(ctx context.Context, req *wsmanapi.DescribeWorkspaceRequest) (*wsmanapi.DescribeWorkspaceResponse, error)
        +Subscribe(req *wsmanapi.SubscribeRequest, srv wsmanapi.WorkspaceManager_SubscribeServer) error
        +MarkActive(ctx context.Context, req *wsmanapi.MarkActiveRequest) (*wsmanapi.MarkActiveResponse, error)
        +SetTimeout(ctx context.Context, req *wsmanapi.SetTimeoutRequest) (*wsmanapi.SetTimeoutResponse, error)
        +ControlPort(ctx context.Context, req *wsmanapi.ControlPortRequest) (*wsmanapi.ControlPortResponse, error)
        +TakeSnapshot(ctx context.Context, req *wsmanapi.TakeSnapshotRequest) (*wsmanapi.TakeSnapshotResponse, error)
        +ControlAdmission(ctx context.Context, req *wsmanapi.ControlAdmissionRequest) (*wsmanapi.ControlAdmissionResponse, error)
        +UpdateSSHKey(ctx context.Context, req *wsmanapi.UpdateSSHKeyRequest) (*wsmanapi.UpdateSSHKeyResponse, error)
        +DescribeCluster(ctx context.Context, req *wsmanapi.DescribeClusterRequest) (*wsmanapi.DescribeClusterResponse, error)
    }
```

The service interacts with the Kubernetes API to create and manage Workspace resources. It also maintains a subscription system that allows clients to receive real-time updates about workspace status changes.

Sources:
- [components/ws-manager-mk2/service/manager.go:72-94](components/ws-manager-mk2/service/manager.go:72-94)
- [components/ws-manager-mk2/service/manager.go:105-339](components/ws-manager-mk2/service/manager.go:105-339)
- [components/ws-manager-mk2/service/manager.go:400-636](components/ws-manager-mk2/service/manager.go:400-636)

## Metrics and Monitoring

The Workspace Controller collects various metrics about workspace usage:

| Metric | Description |
| ------ | ----------- |
| workspace_startup_seconds | Time it took for workspace pods to reach the running phase |
| workspace_pending_seconds | Time the workspace spent in pending phase |
| workspace_creating_seconds | Time the workspace spent in creating phase |
| workspace_starts_failure_total | Total number of workspaces that failed to start |
| workspace_failure_total | Total number of workspaces that had a failed condition |
| workspace_stops_total | Total number of workspaces stopped |
| workspace_recreations_total | Total number of workspace recreations |
| workspace_backups_total | Total number of workspace backups |
| workspace_backups_failure_total | Total number of workspace backup failures |
| workspace_restores_total | Total number of workspace restores |
| workspace_restores_failure_total | Total number of workspace restore failures |
| workspace_node_utilization | Workspace utilization per node |
| workspace_activity_total | Total workspace activity |

The metrics are collected during the reconciliation process and are updated as workspaces change state. They are exposed via Prometheus and can be used for monitoring and alerting.

```mermaid
flowchart TD
    A["updateMetrics"] --> B{"Workspace in cache?"}
    B -->|"No"| C["Add to cache"]
    B -->|"Yes"| D["Get last state"]
    
    D --> E{"Content init failed?"}
    E -->|"Yes"| F["Count restore failure"]
    
    D --> G{"Workspace failed?"}
    G -->|"Yes"| H["Count workspace failure"]
    
    D --> I{"Phase changed to Pending?"}
    I -->|"Yes"| J["Record pending start time"]
    
    D --> K{"Phase changed from Pending?"}
    K -->|"Yes"| L["Record pending time"]
    
    D --> M{"Phase changed to Creating?"}
    M -->|"Yes"| N["Record creating start time"]
    
    D --> O{"Phase changed from Creating?"}
    O -->|"Yes"| P["Record creating time"]
    
    D --> Q{"Content ready?"}
    Q -->|"Yes"| R["Count total restores"]
    
    D --> S{"Backup failed?"}
    S -->|"Yes"| T["Count backup failures"]
    
    D --> U{"Backup completed?"}
    U -->|"Yes"| V["Count backups"]
    
    D --> W{"Phase changed to Running?"}
    W -->|"Yes"| X["Record startup time"]
    
    D --> Y{"Pod recreated?"}
    Y -->|"Yes"| Z["Count recreations"]
    
    D --> AA{"Phase changed to Stopped?"}
    AA -->|"Yes"| AB["Count stop"]
    AB --> AC{"Start failure?"}
    AC -->|"Yes"| AD["Count start failures"]
    AC -->|"No"| AE["Forget workspace"]
```

Sources:
- [components/ws-manager-mk2/controllers/metrics.go:23-40](components/ws-manager-mk2/controllers/metrics.go:23-40)
- [components/ws-manager-mk2/controllers/metrics.go:86-162](components/ws-manager-mk2/controllers/metrics.go:86-162)
- [components/ws-manager-mk2/controllers/workspace_controller.go:391-464](components/ws-manager-mk2/controllers/workspace_controller.go:391-464)

## Configuration

The Workspace Controller can be configured through a configuration file with settings for:

| Option | Description |
| ------ | ----------- |
| Namespace | The namespace where workspaces are created |
| SecretsNamespace | The namespace for workspace secrets |
| SchedulerName | The Kubernetes scheduler to use |
| SeccompProfile | The seccomp profile for workspace pods |
| WorkspaceURLTemplate | Template for workspace URLs |
| WorkspaceHostPath | Path on the node for workspace data |
| WorkspaceClasses | Different resource classes for workspaces |
| Timeouts | Configuration for various workspace timeouts |

Sources:
- [components/ws-manager-api/go/config/config.go:77-150](components/ws-manager-api/go/config/config.go:77-150)
- [install/installer/pkg/components/ws-manager-mk2/configmap.go:28-72](install/installer/pkg/components/ws-manager-mk2/configmap.go:28-72)

---

# Page: Workspace Supervisor

# Workspace Supervisor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/common-go/experiments/flags.go](components/common-go/experiments/flags.go)
- [components/common-go/process/process.go](components/common-go/process/process.go)
- [components/common-go/process/process_test.go](components/common-go/process/process_test.go)
- [components/ide/code/codehelper/leeway.Dockerfile](components/ide/code/codehelper/leeway.Dockerfile)
- [components/public-api-server/pkg/auth/session_jwt.go](components/public-api-server/pkg/auth/session_jwt.go)
- [components/supervisor/BUILD.yaml](components/supervisor/BUILD.yaml)
- [components/supervisor/browser.sh](components/supervisor/browser.sh)
- [components/supervisor/leeway.Dockerfile](components/supervisor/leeway.Dockerfile)
- [components/supervisor/openssh/BUILD.yaml](components/supervisor/openssh/BUILD.yaml)
- [components/supervisor/openssh/leeway.Dockerfile](components/supervisor/openssh/leeway.Dockerfile)
- [components/supervisor/pkg/supervisor/config.go](components/supervisor/pkg/supervisor/config.go)
- [components/supervisor/pkg/supervisor/ssh.go](components/supervisor/pkg/supervisor/ssh.go)
- [components/supervisor/pkg/supervisor/supervisor.go](components/supervisor/pkg/supervisor/supervisor.go)
- [components/supervisor/pkg/supervisor/supervisor_test.go](components/supervisor/pkg/supervisor/supervisor_test.go)
- [components/supervisor/pkg/supervisor/tasks.go](components/supervisor/pkg/supervisor/tasks.go)
- [components/supervisor/pkg/supervisor/tasks_test.go](components/supervisor/pkg/supervisor/tasks_test.go)
- [components/supervisor/pkg/terminal/service.go](components/supervisor/pkg/terminal/service.go)
- [components/supervisor/pkg/terminal/terminal.go](components/supervisor/pkg/terminal/terminal.go)
- [components/supervisor/pkg/terminal/terminal_test.go](components/supervisor/pkg/terminal/terminal_test.go)

</details>



The Workspace Supervisor is a critical component in Gitpod's workspace infrastructure that orchestrates and manages the lifecycle of a Gitpod workspace. It acts as the central coordination point between the IDE, terminal sessions, ports, SSH access, and various other services within a workspace. This document details the architecture, components, and responsibilities of the Workspace Supervisor.

For information about how the Workspace Supervisor fits into the larger Kubernetes infrastructure, see [Workspace Controller](3.2). For details on IDE integration, see [IDE Integration](6).

## 1. Overview and Architecture

The Workspace Supervisor is a Go-based service that runs as the primary process within each workspace pod. It's responsible for initializing the workspace environment, starting the IDE, managing terminal sessions, handling SSH connections, and providing a unified API for workspace operations.

```mermaid
graph TB
    subgraph "Workspace Pod"
        Supervisor["Supervisor Process"]
        IDE["IDE Process"]
        SSH["SSH Server"]
        Terminals["Terminal Sessions"]
        
        Supervisor -->|"starts & monitors"| IDE
        Supervisor -->|"manages"| SSH
        Supervisor -->|"controls"| Terminals
        Supervisor -->|"exposes"| API["API Endpoint (gRPC/REST)"]
        Supervisor -->|"tracks"| ContentState["Content State"]
        Supervisor -->|"executes"| Tasks["Workspace Tasks"]
        Supervisor -->|"manages"| Ports["Port Forwarding"]
    end
    
    ExternalClients["External Clients"] -->|"connect via"| API
    ExternalClients -->|"connect via"| SSH
    Gitpod["Gitpod Server API"] <-->|"communicates with"| Supervisor
    IDEClients["IDE Clients"] -->|"connect to"| IDE
```

Sources:
- [components/supervisor/pkg/supervisor/supervisor.go:90-101](components/supervisor/pkg/supervisor/supervisor.go:90-101)
- [components/supervisor/pkg/supervisor/supervisor.go:162-164](components/supervisor/pkg/supervisor/supervisor.go:162-164)
- [components/supervisor/pkg/supervisor/supervisor.go:382-404](components/supervisor/pkg/supervisor/supervisor.go:382-404)

### 1.1 Key Responsibilities

The Workspace Supervisor has several key responsibilities:

1. **Process Management**: Starting, monitoring, and gracefully stopping the IDE process
2. **API Services**: Providing a unified gRPC/REST API for workspace operations
3. **Content Management**: Tracking workspace content initialization status
4. **Terminal Management**: Providing terminal sessions via a multiplexer
5. **SSH Access**: Managing SSH access to the workspace
6. **Port Forwarding**: Handling port exposure and tunneling
7. **Task Execution**: Running workspace initialization and user tasks
8. **Token Management**: Managing authentication tokens for various services
9. **Lifecycle Management**: Handling workspace startup and graceful shutdown

Sources:
- [components/supervisor/pkg/supervisor/supervisor.go:162-544](components/supervisor/pkg/supervisor/supervisor.go:162-544)
- [components/supervisor/pkg/supervisor/ssh.go:25-84](components/supervisor/pkg/supervisor/ssh.go:25-84)
- [components/supervisor/pkg/supervisor/tasks.go:99-113](components/supervisor/pkg/supervisor/tasks.go:99-113)

## 2. Core Components

### 2.1 Supervisor Process

The main supervisor process is the entry point and coordinator of all other components. It initializes the workspace environment, starts services, and monitors the health of components.

```mermaid
flowchart TB
    Run["Run()"]
    Config["GetConfig()"]
    AddGitpodUser["AddGitpodUserIfNotExists()"]
    PrepareEnv["buildChildProcEnv()"]
    StartContent["startContentInit()"]
    StartAPI["startAPIEndpoint()"]
    StartSSH["startSSHServer()"]
    StartIDE["startAndWatchIDE()"]
    
    Run --> Config
    Run --> AddGitpodUser
    Run --> PrepareEnv
    Run --> StartContent
    Run --> StartAPI
    Run --> StartSSH
    Run --> StartIDE
    
    subgraph "Signal Handling"
        HandleSignals["Signal Handlers"]
        GracefulShutdown["Graceful Shutdown"]
        
        HandleSignals --> GracefulShutdown
    end
    
    Run -->|"monitors"| HandleSignals
```

Sources:
- [components/supervisor/pkg/supervisor/supervisor.go:162-544](components/supervisor/pkg/supervisor/supervisor.go:162-544)
- [components/supervisor/pkg/supervisor/config.go:569-714](components/supervisor/pkg/supervisor/config.go:569-714)
- [components/supervisor/pkg/supervisor/supervisor.go:419-464](components/supervisor/pkg/supervisor/supervisor.go:419-464)

### 2.2 API Endpoint

The API Endpoint provides gRPC and REST interfaces for interacting with the workspace. It exposes several services for managing different aspects of the workspace.

```mermaid
graph TD
    APIEndpoint["API Endpoint"]
    
    APIEndpoint --> StatusService["statusService"]
    APIEndpoint --> TerminalService["termMuxSrv"]
    APIEndpoint --> TokenService["tokenService"]
    APIEndpoint --> NotificationService["notificationService"]
    APIEndpoint --> InfoService["InfoService"]
    APIEndpoint --> ControlService["ControlService"]
    APIEndpoint --> PortService["portService"]
    APIEndpoint --> TaskService["taskService"]
    
    StatusService --> IDEStatus["IDEStatus()"]
    StatusService --> ContentStatus["ContentStatus()"]
    StatusService --> PortsStatus["PortsStatus()"]
    StatusService --> TasksStatus["TasksStatus()"]
    
    TerminalService --> OpenTerminal["Open()"]
    TerminalService --> ResizeTerminal["SetSize()"]
    TerminalService --> WriteTerminal["Write()"]
    
    TokenService --> GetToken["GetToken()"]
    TokenService --> SetToken["SetToken()"]
    TokenService --> ClearToken["ClearToken()"]
    
    InfoService --> WorkspaceInfo["WorkspaceInfo()"]
    
    ControlService --> ExposePort["ExposePort()"]
    ControlService --> CreateSSHKeyPair["CreateSSHKeyPair()"]
    ControlService --> SendHeartBeat["SendHeartBeat()"]
    
    TaskService --> ListTasks["ListTasks()"]
    TaskService --> AttachTask["AttachTask()"]
```

Sources:
- [components/supervisor/pkg/supervisor/supervisor.go:382-404](components/supervisor/pkg/supervisor/supervisor.go:382-404)
- [components/supervisor/pkg/terminal/service.go:28-367](components/supervisor/pkg/terminal/service.go:28-367)
- [components/supervisor/pkg/supervisor/tasks.go:99-113](components/supervisor/pkg/supervisor/tasks.go:99-113)

### 2.3 Content State Management

The Content State Manager tracks the initialization status of the workspace content. It provides a mechanism for other components to wait until the workspace content is ready before proceeding.

```mermaid
sequenceDiagram
    participant Supervisor
    participant ContentState as "InMemoryContentState"
    participant ContentInit
    participant IDE
    participant Tasks as "taskManager"
    
    Supervisor->>ContentState: Create InMemoryContentState
    Supervisor->>ContentInit: Start content initialization
    ContentInit-->>ContentState: MarkContentReady()
    ContentState-->>Supervisor: ContentReady() channel closed
    
    Supervisor->>IDE: Start IDE process
    Supervisor->>Tasks: Start tasks
```

Sources:
- [components/supervisor/pkg/supervisor/supervisor.go:446-453](components/supervisor/pkg/supervisor/supervisor.go:446-453)
- [components/supervisor/pkg/supervisor/supervisor.go:916-917](components/supervisor/pkg/supervisor/supervisor.go:916-917)
- [components/supervisor/pkg/supervisor/tasks.go:200-204](components/supervisor/pkg/supervisor/tasks.go:200-204)

## 3. IDE Management

The Supervisor is responsible for starting, monitoring, and gracefully stopping IDE processes. It supports both web-based and desktop IDEs.

### 3.1 IDE Lifecycle

```mermaid
stateDiagram-v2
    [*] --> PrepareIDE
    PrepareIDE --> LaunchIDE
    LaunchIDE --> MonitorIDE
    MonitorIDE --> IDEReady: "IDE starts successfully"
    MonitorIDE --> IDEFailed: "IDE crashes"
    IDEFailed --> LaunchIDE: "Restart if not shutdown"
    IDEReady --> Shutdown: "Shutdown signal"
    Shutdown --> [*]
```

Sources:
- [components/supervisor/pkg/supervisor/supervisor.go:906-1010](components/supervisor/pkg/supervisor/supervisor.go:906-1010)
- [components/supervisor/pkg/supervisor/supervisor.go:1012-1080](components/supervisor/pkg/supervisor/supervisor.go:1012-1080)

### 3.2 IDE Readiness Handling

The supervisor tracks IDE readiness and provides this information through the StatusService. It implements different readiness probe types (process-based and HTTP-based) to determine when the IDE is ready to use.

```mermaid
graph TD
    IDE["IDE Process"]
    ReadinessProbe["runIDEReadinessProbe()"]
    IDEReadyState["ideReadyState"]
    StatusService["statusService"]
    Client["Client"]
    
    IDE -->|"starts"| ReadinessProbe
    ReadinessProbe -->|"updates"| IDEReadyState
    IDEReadyState -->|"provides status to"| StatusService
    Client -->|"queries"| StatusService
    Client -->|"waits for"| IDEReadyState
```

Sources:
- [components/supervisor/pkg/supervisor/supervisor.go:1039-1041](components/supervisor/pkg/supervisor/supervisor.go:1039-1041)
- [components/supervisor/pkg/supervisor/config.go:114-170](components/supervisor/pkg/supervisor/config.go:114-170)
- [components/supervisor/pkg/supervisor/supervisor.go:561-583](components/supervisor/pkg/supervisor/supervisor.go:561-583)

## 4. SSH Server

The Supervisor includes an SSH server that provides SSH access to the workspace. This allows users to connect to their workspace using standard SSH clients.

### 4.1 SSH Server Setup

```mermaid
graph TD
    Supervisor["Supervisor"]
    NewSSHServer["newSSHServer()"]
    PrepareSSHKey["prepareSSHKey()"]
    EnsureSSHDir["ensureSSHDir()"]
    EnsureCAFile["ensureSSHCAFile()"]
    EnsurePrivsepDir["ensurePrivsepDir()"]
    ConfigureSSHDefaultDir["configureSSHDefaultDir()"]
    ConfigureSSHMessageOfTheDay["configureSSHMessageOfTheDay()"]
    SSHServer["sshServer"]
    
    Supervisor -->|"calls"| NewSSHServer
    NewSSHServer -->|"calls"| PrepareSSHKey
    NewSSHServer -->|"calls"| EnsureSSHDir
    NewSSHServer -->|"calls"| EnsureCAFile
    NewSSHServer -->|"calls"| EnsurePrivsepDir
    Supervisor -->|"calls"| ConfigureSSHDefaultDir
    Supervisor -->|"calls"| ConfigureSSHMessageOfTheDay
    NewSSHServer -->|"returns"| SSHServer
    SSHServer -->|"listenAndServe()"| Connections["SSH Connections"]
```

Sources:
- [components/supervisor/pkg/supervisor/ssh.go:25-61](components/supervisor/pkg/supervisor/ssh.go:25-61)
- [components/supervisor/pkg/supervisor/ssh.go:72-208](components/supervisor/pkg/supervisor/ssh.go:72-208)
- [components/supervisor/pkg/supervisor/supervisor.go:459-460](components/supervisor/pkg/supervisor/supervisor.go:459-460)

### 4.2 SSH Connection Handling

```mermaid
sequenceDiagram
    participant Client as "SSH Client"
    participant Server as "sshServer"
    participant OpenSSH as "OpenSSH sshd"
    participant Supervisor
    participant CAKeys as "TrustedUserCAKeys"
    
    Client->>Server: Connect to SSHPort
    Server->>Server: Accept connection
    Server->>OpenSSH: Start OpenSSH with connection
    OpenSSH->>CAKeys: Validate client certificate
    OpenSSH->>Supervisor: Get environment variables
    Supervisor->>OpenSSH: Provide environment
    OpenSSH->>Client: Established connection
```

Sources:
- [components/supervisor/pkg/supervisor/ssh.go:72-208](components/supervisor/pkg/supervisor/ssh.go:72-208)
- [components/supervisor/openssh/leeway.Dockerfile:1-71](components/supervisor/openssh/leeway.Dockerfile:1-71)
- [components/supervisor/pkg/supervisor/ssh.go:108-147](components/supervisor/pkg/supervisor/ssh.go:108-147)

## 5. Services API

The Supervisor exposes several services through its API endpoint. These services provide various workspace management capabilities.

### 5.1 Status Service

The Status Service provides information about the status of different aspects of the workspace, including the IDE, content, ports, and tasks.

```mermaid
classDiagram
    class statusService {
        +willShutdownCtx context.Context
        +ContentState ContentState
        +Ports ports.PortsInterface
        +Tasks *tasksManager
        +ideReady *ideReadyState
        +desktopIdeReady *ideReadyState
        +topService *TopService
        +SupervisorStatus() *api.SupervisorStatusResponse
        +IDEStatus() *api.IDEStatusResponse
        +ContentStatus() *api.ContentStatusResponse
        +PortsStatus() *api.PortsStatusResponse
        +TasksStatus() *api.TasksStatusResponse
    }
```

Sources:
- [components/supervisor/pkg/supervisor/supervisor.go:383-391](components/supervisor/pkg/supervisor/supervisor.go:383-391)
- [components/supervisor/pkg/supervisor/services.go:104-300](components/supervisor/pkg/supervisor/services.go:104-300)

### 5.2 Terminal Service

The Terminal Service provides terminal management capabilities, allowing clients to open, resize, and interact with terminal sessions.

```mermaid
graph LR
    TerminalService["MuxTerminalService"] -->|"uses"| TerminalMux["Mux"]
    TerminalMux -->|"Start()"| TerminalSession["Term"]
    TerminalSession -->|"runs as"| GitpodUser["Gitpod User (uid: 33333)"]
    TerminalSession -->|"has"| PTY["PTY"]
    TerminalSession -->|"has"| Stdout["multiWriter"]
    Client["Client"] -->|"Listen()"| Stdout
    Client -->|"Write()"| PTY
```

Sources:
- [components/supervisor/pkg/terminal/service.go:28-42](components/supervisor/pkg/terminal/service.go:28-42)
- [components/supervisor/pkg/terminal/terminal.go:46-52](components/supervisor/pkg/terminal/terminal.go:46-52)
- [components/supervisor/pkg/terminal/terminal.go:76-90](components/supervisor/pkg/terminal/terminal.go:76-90)
- [components/supervisor/pkg/supervisor/supervisor.go:76-80](components/supervisor/pkg/supervisor/supervisor.go:76-80)

### 5.3 Token Service

The Token Service manages authentication tokens for various services, including Git operations and API access.

```mermaid
classDiagram
    class InMemoryTokenService {
        +mu sync.RWMutex
        +token map[string][]*Token
        +provider map[string][]tokenProvider
        +GetToken() *api.GetTokenResponse
        +SetToken() *api.SetTokenResponse
        +ClearToken() *api.ClearTokenResponse
    }
    
    class Token {
        +User string
        +Token string
        +Host string
        +Scope map[string]struct{}
        +ExpiryDate *time.Time
        +Reuse api.TokenReuse
        +Match() bool
        +HasScopes() bool
    }
    
    class GitTokenProvider {
        +gitpodService serverapi.APIInterface
        +config WorkspaceConfig
        +notificationService *NotificationService
        +GetToken() (string, string, error)
    }
    
    InMemoryTokenService --> Token
    InMemoryTokenService --> GitTokenProvider : uses
```

Sources:
- [components/supervisor/pkg/supervisor/services.go:303-545](components/supervisor/pkg/supervisor/services.go:303-545)
- [components/supervisor/pkg/supervisor/supervisor.go:291-292](components/supervisor/pkg/supervisor/supervisor.go:291-292)

### 5.4 Control Service

The Control Service provides control operations for the workspace, such as exposing ports, creating SSH key pairs, and sending heartbeats.

```mermaid
classDiagram
    class ControlService {
        +portsManager *ports.Manager
        +gitpodService serverapi.APIInterface
        +privateKey string
        +publicKey string
        +hostKey *api.SSHPublicKey
        +ExposePort() *api.ExposePortResponse
        +CreateSSHKeyPair() *api.CreateSSHKeyPairResponse
        +SendHeartBeat() *api.SendHeartBeatResponse
    }
```

Sources:
- [components/supervisor/pkg/supervisor/services.go:733-881](components/supervisor/pkg/supervisor/services.go:733-881)
- [components/supervisor/pkg/supervisor/supervisor.go:396](components/supervisor/pkg/supervisor/supervisor.go:396)

## 6. External Communication

The Supervisor communicates with external services, particularly the Gitpod Server API, to integrate with the broader Gitpod ecosystem.

### 6.1 GitpodService Integration

```mermaid
graph TB
    Supervisor["Supervisor"]
    GitpodService["serverapi.APIInterface"]
    PublicAPI["Gitpod Public API"]
    
    Supervisor -->|"uses"| GitpodService
    GitpodService -->|"connects to"| PublicAPI
    
    subgraph "GitpodService Methods"
        GetToken["GetToken()"]
        OpenPort["OpenPort()"]
        UpdateGitStatus["UpdateGitStatus()"]
        WorkspaceUpdates["WorkspaceUpdates()"]
        SendHeartbeat["SendHeartbeat()"]
        RegisterMetrics["RegisterMetrics()"]
    end
    
    GitpodService --> GetToken
    GitpodService --> OpenPort
    GitpodService --> UpdateGitStatus
    GitpodService --> WorkspaceUpdates
    GitpodService --> SendHeartbeat
    GitpodService --> RegisterMetrics
```

Sources:
- [components/supervisor/pkg/serverapi/publicapi.go:31-385](components/supervisor/pkg/serverapi/publicapi.go:31-385)
- [components/supervisor/pkg/supervisor/supervisor.go:273-282](components/supervisor/pkg/supervisor/supervisor.go:273-282)
- [components/supervisor/pkg/supervisor/supervisor.go:334-335](components/supervisor/pkg/supervisor/supervisor.go:334-335)

### 6.2 Heartbeat Mechanism

The Supervisor sends periodic heartbeats to the Gitpod Server to indicate that the workspace is still active. This prevents the workspace from being automatically stopped due to inactivity.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant API as "API Endpoint"
    participant ControlService
    participant GitpodService as "serverapi.APIInterface"
    participant PublicAPI as "Gitpod Public API"
    
    Note over Client: User action
    Client->>API: SendHeartBeat request
    API->>ControlService: SendHeartBeat()
    ControlService->>GitpodService: SendHeartbeat()
    GitpodService->>PublicAPI: SendHeartbeat()
    PublicAPI-->>GitpodService: Response
    GitpodService-->>ControlService: Response
    ControlService-->>API: Response
    API-->>Client: SendHeartBeat response
```

Sources:
- [components/supervisor/pkg/serverapi/publicapi.go:74-94](components/supervisor/pkg/serverapi/publicapi.go:74-94)
- [components/supervisor/pkg/supervisor/services.go:878-881](components/supervisor/pkg/supervisor/services.go:878-881)

## 7. Workspace Lifecycle Management

### 7.1 Initialization Sequence

```mermaid
sequenceDiagram
    participant Pod as "Workspace Pod"
    participant Supervisor as "Run()"
    participant Config as "GetConfig()"
    participant ContentState as "InMemoryContentState"
    participant APIEndpoint as "startAPIEndpoint()"
    participant SSHServer as "startSSHServer()"
    participant ContentInit as "startContentInit()"
    participant IDE as "startAndWatchIDE()"
    participant Tasks as "taskManager.Run()"
    
    Pod->>Supervisor: Start
    Supervisor->>Config: Load configuration
    Supervisor->>Supervisor: AddGitpodUserIfNotExists()
    Supervisor->>Supervisor: configureGit()
    Supervisor->>ContentState: Create
    
    par Parallel Initialization
        Supervisor->>ContentInit: Start content initialization
        Supervisor->>APIEndpoint: Start API endpoint
        Supervisor->>SSHServer: Start SSH server
    end
    
    ContentInit-->>ContentState: MarkContentReady()
    ContentState-->>Supervisor: ContentReady() channel closed
    Supervisor->>IDE: Start IDE process
    IDE-->>Supervisor: IDE ready
    Supervisor->>Tasks: Start workspace tasks
```

Sources:
- [components/supervisor/pkg/supervisor/supervisor.go:162-464](components/supervisor/pkg/supervisor/supervisor.go:162-464)
- [components/supervisor/pkg/supervisor/config.go:569-714](components/supervisor/pkg/supervisor/config.go:569-714)
- [components/supervisor/pkg/supervisor/supervisor.go:419-453](components/supervisor/pkg/supervisor/supervisor.go:419-453)

### 7.2 Graceful Shutdown

```mermaid
sequenceDiagram
    participant Pod as "Workspace Pod"
    participant Supervisor as "Run()"
    participant WillShutdown as "willShutdownCtx"
    participant GitStatus as "gitStatusService"
    participant Tasks as "taskManager"
    participant IDE as "IDE Process"
    participant Terminal as "termMux"
    
    Pod->>Supervisor: SIGTERM
    Supervisor->>WillShutdown: fireWillShutdown()
    Supervisor->>GitStatus: Wait for git status to persist
    Supervisor->>Tasks: Wait for tasks to complete
    Supervisor->>IDE: Terminate with grace period
    IDE-->>Supervisor: Terminated
    Supervisor->>Terminal: Close all terminals
    Supervisor-->>Pod: Exit
```

Sources:
- [components/supervisor/pkg/supervisor/supervisor.go:516-543](components/supervisor/pkg/supervisor/supervisor.go:516-543)
- [components/supervisor/pkg/supervisor/supervisor.go:997-1009](components/supervisor/pkg/supervisor/supervisor.go:997-1009)
- [components/supervisor/pkg/terminal/terminal.go:125-160](components/supervisor/pkg/terminal/terminal.go:125-160)

## 8. Configuration

The Supervisor's behavior is controlled by several configuration sources, including environment variables, configuration files, and runtime parameters.

### 8.1 Configuration Structure

```mermaid
classDiagram
    class Config {
        +StaticConfig StaticConfig
        +IDE IDEConfig
        +DesktopIDEs []*IDEConfig
        +WorkspaceConfig WorkspaceConfig
        +Validate() error
        +IDELogRateLimit() int
        +GetDesktopIDE() *IDEConfig
        +getGitpodTasks() (tasks []TaskConfig, err error)
    }
    
    class StaticConfig {
        +IDEConfigLocation string
        +DesktopIDERoot string
        +FrontendLocation string
        +APIEndpointPort int
        +SSHPort int
        +Validate() error
    }
    
    class IDEConfig {
        +Name string
        +DisplayName string
        +Version string
        +Entrypoint string
        +EntrypointArgs []string
        +LogRateLimit int
        +ReadinessProbe struct
        +Env *orderedmap.OrderedMap
        +Prebuild *struct
        +GetUniqueKey() string
        +PrebuildTaskName() string
        +Validate() error
    }
    
    class WorkspaceConfig {
        +WorkspaceContextURL string
        +WorkspaceUrl string
        +WorkspaceClass string
        +WorkspaceClassInfo *WorkspaceClassInfo
        +DefaultWorkspaceImage string
        +IDEPort int
        +IDEAlias string
        +WorkspaceRoot string
        +RepoRoot string
        +RepoRoots string
        +GitUsername string
        +GitEmail string
        +WorkspaceID string
        +WorkspaceInstanceID string
        +GitpodHost string
        +GitpodTasks string
        +GitpodHeadless string
        +DotfileRepo string
        +EnvvarOTS string
        +OwnerId string
        +ConfigcatEnabled bool
        +SSHGatewayCAPublicKey string
        +Validate() error
        +GetTokens() ([]WorkspaceGitpodToken, error)
        +GitpodAPIEndpoint() (endpoint, host string, err error)
        +isPrebuild() bool
        +isHeadless() bool
        +isDebugWorkspace() bool
        +GetTerminationGracePeriod() time.Duration
    }
    
    Config *-- StaticConfig
    Config *-- IDEConfig
    Config *-- WorkspaceConfig
```

Sources:
- [components/supervisor/pkg/supervisor/config.go:41-714](components/supervisor/pkg/supervisor/config.go:41-714)
- [components/supervisor/pkg/supervisor/config.go:236-356](components/supervisor/pkg/supervisor/config.go:236-356)
- [components/supervisor/pkg/supervisor/config.go:401-567](components/supervisor/pkg/supervisor/config.go:401-567)

## 9. Conclusion

The Workspace Supervisor is a central component in Gitpod's workspace architecture, responsible for coordinating various aspects of the workspace environment. It provides a unified API for workspace operations, manages the IDE process, handles SSH access, and integrates with the broader Gitpod ecosystem. Understanding the Supervisor's architecture and capabilities is essential for developing and troubleshooting Gitpod workspaces.

---

# Page: Image Building and Registry

# Image Building and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/blobserve/go.mod](components/blobserve/go.mod)
- [components/blobserve/go.sum](components/blobserve/go.sum)
- [components/image-builder-bob/go.mod](components/image-builder-bob/go.mod)
- [components/image-builder-bob/go.sum](components/image-builder-bob/go.sum)
- [components/image-builder-mk3/go.mod](components/image-builder-mk3/go.mod)
- [components/image-builder-mk3/go.sum](components/image-builder-mk3/go.sum)
- [components/registry-facade/go.mod](components/registry-facade/go.mod)
- [components/registry-facade/go.sum](components/registry-facade/go.sum)
- [components/ws-daemon/go.mod](components/ws-daemon/go.mod)
- [components/ws-daemon/go.sum](components/ws-daemon/go.sum)
- [components/ws-daemon/seccomp-profile-installer/go.mod](components/ws-daemon/seccomp-profile-installer/go.mod)
- [install/installer/go.mod](install/installer/go.mod)
- [install/installer/go.sum](install/installer/go.sum)

</details>



This document describes the image building subsystem in Gitpod, which is responsible for building, storing, and retrieving workspace container images. It covers the components that handle Docker image creation, registry interactions, and image caching for workspaces.

## 1. Architecture Overview

The image building subsystem in Gitpod consists of several key components that work together to:

1. Build custom workspace images based on Dockerfile or configuration
2. Store and retrieve images from container registries
3. Optimize image access for faster workspace startup
4. Handle authentication with private registries

```mermaid
flowchart TB
    subgraph "Image Building Components"
        ImageBuilderMk3["image-builder-mk3"]
        ImageBuilderBob["image-builder-bob"]
        RegFacade["registry-facade"]
        BlobServe["blobserve"]
    end

    subgraph "Server Components"
        GitpodServerImpl["GitpodServerImpl"]
        WorkspaceStarter["WorkspaceStarter"]
        ImageSourceProvider["ImageSourceProvider"]
    end
    
    subgraph "Workspace Infrastructure"
        WSManager["ws-manager"]
        WSDaemon["ws-daemon"]
    end

    GitpodServerImpl -->|"startWorkspace()"| WorkspaceStarter
    WorkspaceStarter -->|"buildWorkspaceImage()"| ImageBuilderMk3
    ImageBuilderMk3 -->|"build()"| ImageBuilderBob
    WorkspaceStarter -->|"resolveBaseImage()"| ImageSourceProvider
    ImageBuilderMk3 -->|"pushImage()"| RegFacade
    RegFacade -->|"cacheImage()"| BlobServe
    BlobServe --> WSDaemon
    RegFacade --> WSManager
```

The diagram above shows the main components involved in the image building process. The `image-builder-mk3` service is the main entry point for image building requests, while `image-builder-bob` handles the actual Docker build process. The `registry-facade` provides a proxy to container registries and works with `blobserve` to optimize image access.

Sources:
- [components/server/src/workspace/workspace-starter.ts](components/server/src/workspace/workspace-starter.ts)
- [components/server/src/workspace/gitpod-server-impl.ts](components/server/src/workspace/gitpod-server-impl.ts)
- [components/gitpod-protocol/src/protocol.ts](components/gitpod-protocol/src/protocol.ts)
- [components/image-builder-mk3/go.mod](components/image-builder-mk3/go.mod)
- [components/image-builder-bob/go.mod](components/image-builder-bob/go.mod)

## 2. Image Building Process

The image building process is initiated during workspace creation and is managed by the `WorkspaceStarter` component. The process varies depending on whether the workspace uses a predefined image, a Dockerfile, or needs a custom image build.

```mermaid
sequenceDiagram
    participant User
    participant GitpodServerImpl as "GitpodServerImpl"
    participant WorkspaceStarter as "WorkspaceStarter"
    participant ImageBuilderClient as "ImageBuilderClient"
    participant ImageBuilderMk3 as "image-builder-mk3"
    participant ImageBuilderBob as "image-builder-bob"
    participant RegistryFacade as "registry-facade"
    
    User->>GitpodServerImpl: createWorkspace()
    GitpodServerImpl->>WorkspaceStarter: startWorkspace()
    Note over WorkspaceStarter: resolveBaseImage() and resolveEnvVars()
    WorkspaceStarter->>WorkspaceStarter: buildWorkspaceImage()
    
    alt Image needs to be built
        WorkspaceStarter->>ImageBuilderClient: build(BuildRequest)
        ImageBuilderClient->>ImageBuilderMk3: Build(ctx, req)
        ImageBuilderMk3->>ImageBuilderBob: build()
        ImageBuilderBob-->>ImageBuilderMk3: Build logs, status updates
        ImageBuilderMk3-->>ImageBuilderClient: Stream build logs
        ImageBuilderClient-->>WorkspaceStarter: Stream build logs
        ImageBuilderBob->>RegistryFacade: Push built image
        RegistryFacade-->>ImageBuilderBob: Image pushed successfully
        ImageBuilderBob-->>ImageBuilderMk3: Build complete
        ImageBuilderMk3-->>ImageBuilderClient: BuildResponse
        ImageBuilderClient-->>WorkspaceStarter: BuildResponse
    else Image already exists
        WorkspaceStarter->>WorkspaceStarter: Use cached image
    end
    
    WorkspaceStarter->>WorkspaceStarter: createSpec()
    WorkspaceStarter->>GitpodServerImpl: StartWorkspaceResult
    GitpodServerImpl-->>User: WorkspaceCreationResult
```

The sequence diagram shows the detailed flow of the image building process, including the interaction between TypeScript components (`GitpodServerImpl`, `WorkspaceStarter`, `ImageBuilderClient`) and Go components (`image-builder-mk3`, `image-builder-bob`, `registry-facade`).

Sources:
- [components/server/src/workspace/workspace-starter.ts](components/server/src/workspace/workspace-starter.ts)
- [components/server/src/workspace/gitpod-server-impl.ts](components/server/src/workspace/gitpod-server-impl.ts)
- [components/image-builder-mk3/go.mod](components/image-builder-mk3/go.mod)
- [components/image-builder-bob/go.mod](components/image-builder-bob/go.mod)

### 2.1 Image Source Resolution

The image source for a workspace is determined by the `ImageSourceProvider`, which interprets the workspace configuration to identify how the workspace image should be obtained:

```mermaid
flowchart TD
    Start["resolveBaseImage()"] --> HasImageSource{"Has workspace.imageSource?"}
    HasImageSource -->|"Yes"| UseExisting["Use existing imageSource"]
    HasImageSource -->|"No"| NeedsResolution["resolveImageSource()"]
    
    NeedsResolution --> HasDockerfile{"Has .gitpod.dockerfile\nor Dockerfile?"}
    HasDockerfile -->|"Yes"| DockerfileSource["new WorkspaceImageSourceDocker()"]
    HasDockerfile -->|"No"| BaseImageSource["new WorkspaceImageSourceReference()"]
    
    DockerfileSource --> Store["Store imageSource in workspace"]
    BaseImageSource --> Store
    UseExisting --> Complete["Return workspace with imageSource"]
    Store --> Complete
```

The `ImageSourceProvider` class is responsible for determining the image source for a workspace. It checks if the workspace already has an image source defined. If not, it resolves the image source based on the workspace configuration:

1. If a Dockerfile is specified (via `.gitpod.dockerfile` or `Dockerfile`), it creates a `WorkspaceImageSourceDocker` object.
2. Otherwise, it creates a `WorkspaceImageSourceReference` object with the base image reference.

The resolved image source is then stored in the workspace object for later use during the build process.

Sources:
- [components/server/src/workspace/workspace-starter.ts](components/server/src/workspace/workspace-starter.ts)
- [components/server/src/workspace/image-source-provider.ts](components/server/src/workspace/image-source-provider.ts)
- [components/gitpod-protocol/src/protocol.ts](components/gitpod-protocol/src/protocol.ts)

### 2.2 Image Building

When a workspace image needs to be built, the `WorkspaceStarter` communicates with the Image Builder service through the `ImageBuilderClientProvider`. The build process involves:

1. Creating a `BuildRequest` with appropriate authentication
2. Monitoring the build status and logs
3. Handling build completion or failure

The `buildWorkspaceImage` method in `WorkspaceStarter` is responsible for initiating the image build process:

```mermaid
flowchart TD
    Start["buildWorkspaceImage()"] --> NeedsBuild{"Needs image build?"}
    NeedsBuild -->|"No"| UseExisting["Use existing image"]
    NeedsBuild -->|"Yes"| PrepBuild["Prepare build request"]
    
    PrepBuild --> SetupAuth["Setup registry authentication"]
    SetupAuth --> CreateReq["Create BuildRequest"]
    CreateReq --> StartBuild["client.build(req)"]
    
    StartBuild --> MonitorBuild["Monitor build progress"]
    MonitorBuild --> BuildSuccess{"Build successful?"}
    
    BuildSuccess -->|"Yes"| UpdateImage["Update workspace with built image"]
    BuildSuccess -->|"No"| HandleError["Throw BuildFailedError"]
    
    UpdateImage --> Complete["Return workspace with built image"]
    UseExisting --> Complete
```

The `BuildRequest` contains:
- `ref`: The reference for the image to be built
- `source`: The source for the build (Dockerfile or reference)
- `buildArgs`: Build arguments for the Docker build
- `auth`: Authentication information for private registries
- `triggeredBy`: User ID of the user who triggered the build

The image builder service (`image-builder-mk3`) receives this request and delegates the actual build to `image-builder-bob`, which performs the Docker build operation.

Sources:
- [components/server/src/workspace/workspace-starter.ts](components/server/src/workspace/workspace-starter.ts)
- [components/image-builder-mk3/go.mod](components/image-builder-mk3/go.mod)
- [components/image-builder-bob/go.mod](components/image-builder-bob/go.mod)
- [components/image-builder/api](components/image-builder/api)

## 3. Registry Authentication

Gitpod supports using private Docker images through registry authentication. This is handled via the `GITPOD_IMAGE_AUTH` environment variable, which can be set as a user, project, or organization environment variable.

### 3.1 Authentication Format

The `GITPOD_IMAGE_AUTH` environment variable follows this format:
```
host1:token1,host2:token2
```

The system parses this variable to extract the authentication tokens for different registry hosts:

```mermaid
flowchart TD
    EnvVar["GITPOD_IMAGE_AUTH\nEnvironment Variable"] -->|"parseAuthString()"| AuthMap["BuildRegistryAuth\n(host → credentials)"]
    AuthMap -->|"Used by"| ImageBuilderMk3["image-builder-mk3"]
    AuthMap -->|"Used by"| RegistryFacade["registry-facade"]
    
    subgraph "Authentication Flow"
        WorkspaceStarter["WorkspaceStarter.buildWorkspaceImage()"]
        -->|"1. Get env vars"| GetEnvVars["getEnvVars()"]
        -->|"2. Extract auth"| ExtractAuth["GITPOD_IMAGE_AUTH value"]
        -->|"3. Parse auth"| ParseAuth["parseAuthString()"]
        -->|"4. Create BuildRegistryAuth"| BuildAuth["new BuildRegistryAuth()"]
        -->|"5. Add to BuildRequest"| AddToRequest["req.setAuth(auth)"]
    end
```

The authentication flow starts in the `WorkspaceStarter.buildWorkspaceImage()` method, which:

1. Retrieves environment variables for the workspace
2. Extracts the `GITPOD_IMAGE_AUTH` value
3. Parses the authentication string into a map of hosts to credentials
4. Creates a `BuildRegistryAuth` object with this information
5. Adds the authentication to the `BuildRequest`

This authentication information is then used by both the `image-builder-mk3` service (for pulling base images and pushing built images) and the `registry-facade` (for accessing private registries).

Sources:
- [components/gitpod-protocol/src/protocol.ts](components/gitpod-protocol/src/protocol.ts)
- [components/server/src/workspace/workspace-starter.ts](components/server/src/workspace/workspace-starter.ts)
- [components/image-builder-mk3/go.mod](components/image-builder-mk3/go.mod)
- [components/registry-facade/go.mod](components/registry-facade/go.mod)

## 4. Registry Facade and BlobServe

The Registry Facade and BlobServe components work together to improve workspace startup performance by efficiently managing container images.

```mermaid
flowchart TD
    subgraph "Image Access System"
        RegistryFacade["registry-facade"]
        BlobServe["blobserve"]
        Redis["Redis Cache"]
    end
    
    subgraph "External Systems"
        DockerRegistry["Docker Registry"]
        Workspace["Workspace Pod"]
        WSDaemon["ws-daemon"]
    end
    
    DockerRegistry -->|"Pull images"| RegistryFacade
    RegistryFacade -->|"Cache image metadata"| Redis
    RegistryFacade -->|"Extract layers"| BlobServe
    BlobServe -->|"Cache filesystem content"| BlobServe
    
    Workspace -->|"Request image"| RegistryFacade
    WSDaemon -->|"Request content"| BlobServe
    
    RegistryFacade -->|"Serve image manifest"| Workspace
    BlobServe -->|"Serve filesystem content"| WSDaemon
```

### 4.1 Registry Facade

The Registry Facade (`registry-facade`) is a Go service that acts as a proxy between workspace instances and container registries. It provides:

1. A unified interface for accessing container images
2. Caching of image metadata in Redis to reduce registry access
3. Authentication handling for private registries
4. Integration with BlobServe for optimized content delivery

The Registry Facade implements a Docker Registry API compatible interface, allowing it to serve as a drop-in replacement for a standard registry. It handles image manifest requests, layer blob requests, and authentication.

Sources:
- [components/registry-facade/go.mod](components/registry-facade/go.mod)
- [components/registry-facade/go.sum](components/registry-facade/go.sum)

### 4.2 BlobServe

BlobServe (`blobserve`) is a Go service responsible for efficiently serving container image contents:

1. It extracts and caches container filesystem content
2. Provides fast access to workspace image files
3. Optimizes the delivery of image content to workspaces

BlobServe works by extracting the layers of a container image and storing them in a content-addressable storage system. This allows it to quickly serve the contents of an image without having to pull the entire image or extract it on demand.

The `ws-daemon` component interacts with BlobServe to efficiently access image content during workspace startup, significantly reducing the time required to initialize a workspace.

Sources:
- [components/blobserve/go.mod](components/blobserve/go.mod)
- [components/blobserve/go.sum](components/blobserve/go.sum)
- [components/ws-daemon/go.mod](components/ws-daemon/go.mod)
- [components/ws-daemon/go.sum](components/ws-daemon/go.sum)

## 5. Image Source Types and Data Model

Gitpod supports several types of image sources, defined in the protocol:

```mermaid
classDiagram
    class WorkspaceImageSource {
        <<interface>>
        type: string
    }
    
    class WorkspaceImageSourceDocker {
        type: "docker"
        dockerFileSource: FileSource
        dockerFilePath: string
        dockerFileHash: string
        context: string
    }
    
    class WorkspaceImageSourceReference {
        type: "reference"
        baseImageResolved: string
    }
    
    class BuildRequest {
        ref: string
        source: BuildSource
        buildArgs: string[]
        auth: BuildRegistryAuth
        triggeredBy: string
    }
    
    class BuildSource {
        <<interface>>
    }
    
    class BuildSourceDockerfile {
        contextPath: string
        dockerfilePath: string
        dockerfileContent: string
    }
    
    class BuildSourceReference {
        ref: string
    }
    
    class FileSource {
        <<interface>>
    }
    
    class BuildRegistryAuth {
        auths: Map<string, string>
    }
    
    WorkspaceImageSource <|-- WorkspaceImageSourceDocker
    WorkspaceImageSource <|-- WorkspaceImageSourceReference
    BuildSource <|-- BuildSourceDockerfile
    BuildSource <|-- BuildSourceReference
    BuildRequest --> BuildSource
    BuildRequest --> BuildRegistryAuth
    WorkspaceImageSourceDocker --> FileSource
```

| Image Source Type | Description | Properties |
|-------------------|-------------|------------|
| `WorkspaceImageSourceDocker` | Image built from a Dockerfile | `dockerFileSource`, `dockerFilePath`, `dockerFileHash`, `context` |
| `WorkspaceImageSourceReference` | Pre-built image from a registry | `baseImageResolved` |

The data model shows the relationship between the different types of image sources and build requests. The `WorkspaceImageSource` interface is implemented by two concrete types:

1. `WorkspaceImageSourceDocker`: Represents an image built from a Dockerfile
2. `WorkspaceImageSourceReference`: Represents a pre-built image from a registry

When a build is required, a `BuildRequest` is created with a `BuildSource` (either `BuildSourceDockerfile` or `BuildSourceReference`) and optional authentication information (`BuildRegistryAuth`).

The `ImageSourceProvider` is responsible for creating the appropriate `WorkspaceImageSource` based on the workspace configuration, and the `WorkspaceStarter` converts this into a `BuildRequest` when needed.

Sources:
- [components/gitpod-protocol/src/protocol.ts](components/gitpod-protocol/src/protocol.ts)
- [components/server/src/workspace/workspace-starter.ts](components/server/src/workspace/workspace-starter.ts)
- [components/server/src/workspace/image-source-provider.ts](components/server/src/workspace/image-source-provider.ts)

## 6. Integration with Workspace Creation

When a user creates a workspace, the image building process is a key part of the workspace provisioning:

```mermaid
flowchart TB
    Start["GitpodServerImpl.createWorkspace()"] --> ParseContext["parseContextURL()"]
    ParseContext --> EnvVars["EnvVarService.resolve()"]
    EnvVars --> ConfigProvider["ConfigProvider.fetchConfig()"]
    ConfigProvider --> ImageSource["ImageSourceProvider.resolveImageSource()"]
    ImageSource --> StartWorkspace["startWorkspace()"]
    
    StartWorkspace --> NeedsBuild{"Needs image build?"}
    
    NeedsBuild -->|"Yes"| BuildImage["WorkspaceStarter.buildWorkspaceImage()"]
    NeedsBuild -->|"No"| UseImage["Use existing image"]
    
    BuildImage --> BuildComplete["Image build complete"]
    BuildComplete --> CreateInstance["createSpec() & createWorkspaceInstance()"]
    UseImage --> CreateInstance
    
    CreateInstance --> WSManager["ws-manager.startWorkspace()"]
    WSManager --> Done["Return StartWorkspaceResult"]
```

The workspace creation process involves several components:

1. `GitpodServerImpl.createWorkspace()` initiates the process
2. `parseContextURL()` extracts information from the workspace context URL
3. `EnvVarService.resolve()` resolves environment variables
4. `ConfigProvider.fetchConfig()` retrieves the workspace configuration
5. `ImageSourceProvider.resolveImageSource()` determines the image source
6. `WorkspaceStarter.startWorkspace()` begins the workspace startup process
7. `WorkspaceStarter.buildWorkspaceImage()` builds the workspace image if needed
8. `createSpec()` and `createWorkspaceInstance()` create the workspace specification and instance
9. `ws-manager.startWorkspace()` starts the workspace in Kubernetes

The `buildWorkspaceImage` method is a critical part of this process. It:

1. Determines if an image build is required based on the image source
2. Sets up registry authentication using the `GITPOD_IMAGE_AUTH` environment variable
3. Initiates the build process through the `ImageBuilderClient`
4. Monitors the build progress and streams logs
5. Updates the workspace with the built image information upon completion

Sources:
- [components/server/src/workspace/workspace-starter.ts](components/server/src/workspace/workspace-starter.ts)
- [components/server/src/workspace/gitpod-server-impl.ts](components/server/src/workspace/gitpod-server-impl.ts)
- [components/server/src/workspace/image-source-provider.ts](components/server/src/workspace/image-source-provider.ts)
- [components/server/src/workspace/config-provider.ts](components/server/src/workspace/config-provider.ts)

## 7. Metrics and Monitoring

The Image Building system includes metrics collection to monitor build performance and reliability. These metrics are exposed via Prometheus and can be used to track the health and performance of the image building subsystem.

```mermaid
flowchart TD
    subgraph "Metrics Collection Points"
        WSStarter["WorkspaceStarter"]
        ImgBuilder["image-builder-mk3"]
        RegFacade["registry-facade"]
        BlobServe["blobserve"]
    end
    
    subgraph "Prometheus Metrics"
        BuildsStarted["gitpod_image_builds_started_total"]
        BuildsCompleted["gitpod_image_builds_completed_total"]
        BuildDuration["gitpod_image_build_duration_seconds"]
        BuildErrors["gitpod_failed_instance_starts_total{reason='imageBuilderError'}"]
        RegistryRequests["gitpod_registry_facade_requests_total"]
        BlobServeRequests["gitpod_blobserve_requests_total"]
    end
    
    WSStarter -->|"increaseImageBuildsStartedTotal()"| BuildsStarted
    WSStarter -->|"increaseImageBuildsCompletedTotal()"| BuildsCompleted
    WSStarter -->|"observeImageBuildDuration()"| BuildDuration
    WSStarter -->|"increaseFailedInstanceStartCounter()"| BuildErrors
    
    ImgBuilder -->|"prometheus.Counter"| BuildsStarted
    ImgBuilder -->|"prometheus.Counter"| BuildsCompleted
    ImgBuilder -->|"prometheus.Histogram"| BuildDuration
    
    RegFacade -->|"prometheus.Counter"| RegistryRequests
    BlobServe -->|"prometheus.Counter"| BlobServeRequests
```

Key metrics include:

| Metric | Type | Description |
|--------|------|-------------|
| `gitpod_image_builds_started_total` | Counter | Number of image builds initiated |
| `gitpod_image_builds_completed_total` | Counter | Number of image builds completed successfully |
| `gitpod_image_build_duration_seconds` | Histogram | Duration of image builds |
| `gitpod_failed_instance_starts_total{reason='imageBuilderError'}` | Counter | Number of workspace starts failed due to image build errors |
| `gitpod_registry_facade_requests_total` | Counter | Number of requests to the registry facade |
| `gitpod_blobserve_requests_total` | Counter | Number of requests to blobserve |

These metrics are collected at various points in the image building process:

1. In `WorkspaceStarter` when an image build is started and completed
2. In `image-builder-mk3` during the build process
3. In `registry-facade` when handling registry requests
4. In `blobserve` when serving image content

The metrics help track:
- Number of image builds started and completed
- Build durations and performance
- Build failures and error rates
- Registry access patterns and performance

Sources:
- [components/server/src/prometheus-metrics.ts](components/server/src/prometheus-metrics.ts)
- [components/server/src/workspace/workspace-starter.ts](components/server/src/workspace/workspace-starter.ts)
- [components/image-builder-mk3/go.mod](components/image-builder-mk3/go.mod)
- [components/registry-facade/go.mod](components/registry-facade/go.mod)
- [components/blobserve/go.mod](components/blobserve/go.mod)

## 8. Implementation Components

The image building and registry functionality is implemented across several Go and TypeScript components:

| Component | Language | Purpose |
|-----------|----------|---------|
| `image-builder-mk3` | Go | Main image builder service |
| `image-builder-bob` | Go | Build orchestration backend |
| `registry-facade` | Go | Container registry proxy/cache |
| `blobserve` | Go | Efficient content serving |
| `workspace-starter.ts` | TypeScript | Initiates image building process |
| `image-source-provider.ts` | TypeScript | Resolves image sources |

Sources:
- [components/image-builder-mk3/go.mod](components/image-builder-mk3/go.mod)
- [components/image-builder-bob/go.mod](components/image-builder-bob/go.mod)
- [components/registry-facade/go.mod](components/registry-facade/go.mod)
- [components/blobserve/go.mod](components/blobserve/go.mod)
- [components/server/src/workspace/workspace-starter.ts](components/server/src/workspace/workspace-starter.ts)
- [components/server/src/workspace/config-provider.ts](components/server/src/workspace/config-provider.ts)

---

# Page: Frontend Components

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [README.md](README.md)
- [components/dashboard/src/Analytics.tsx](components/dashboard/src/Analytics.tsx)
- [components/dashboard/src/App.tsx](components/dashboard/src/App.tsx)
- [components/dashboard/src/AppNotifications.tsx](components/dashboard/src/AppNotifications.tsx)
- [components/dashboard/src/Login.tsx](components/dashboard/src/Login.tsx)
- [components/dashboard/src/OnaRightPanel.tsx](components/dashboard/src/OnaRightPanel.tsx)
- [components/dashboard/src/app/AppRoutes.tsx](components/dashboard/src/app/AppRoutes.tsx)
- [components/dashboard/src/components/DateSelector.tsx](components/dashboard/src/components/DateSelector.tsx)
- [components/dashboard/src/components/LinkButton.tsx](components/dashboard/src/components/LinkButton.tsx)
- [components/dashboard/src/components/Loader.tsx](components/dashboard/src/components/Loader.tsx)
- [components/dashboard/src/components/PillLabel.tsx](components/dashboard/src/components/PillLabel.tsx)
- [components/dashboard/src/icons/Spinner.svg](components/dashboard/src/icons/Spinner.svg)
- [components/dashboard/src/icons/gitpod.svg](components/dashboard/src/icons/gitpod.svg)
- [components/dashboard/src/images/ona-application.webp](components/dashboard/src/images/ona-application.webp)
- [components/dashboard/src/images/ona-wordmark.svg](components/dashboard/src/images/ona-wordmark.svg)
- [components/dashboard/src/projects/projects.routes.ts](components/dashboard/src/projects/projects.routes.ts)
- [components/dashboard/src/start/OnaBanner.tsx](components/dashboard/src/start/OnaBanner.tsx)
- [components/dashboard/src/start/StartPage.tsx](components/dashboard/src/start/StartPage.tsx)
- [components/dashboard/src/teams/TeamSettings.tsx](components/dashboard/src/teams/TeamSettings.tsx)
- [components/dashboard/src/workspaces/BlogBanners.tsx](components/dashboard/src/workspaces/BlogBanners.tsx)
- [components/dashboard/src/workspaces/workspaces.routes.ts](components/dashboard/src/workspaces/workspaces.routes.ts)
- [components/server/src/analytics.ts](components/server/src/analytics.ts)

</details>



The Gitpod frontend system provides the client-side interface for the Gitpod development environment platform. It consists of a React-based dashboard application that enables users to manage workspaces, configure settings, collaborate with teams, and interact with the full range of Gitpod features. This document describes the architecture, key components, and interaction patterns of the frontend system.

For information about server-side implementation, see [Server-side Components](#2). For details on workspace management, see [Workspace Management](#3).

## Architecture Overview

The Gitpod frontend is built as a modern single-page application (SPA) using React with TypeScript. It follows a component-based architecture with a clear separation of concerns between UI components, data fetching, and application state management.

```mermaid
flowchart TD
    subgraph "Dashboard Frontend Architecture"
        ReactApp["React Application"]
        Routing["Routing System"]
        Components["UI Components"]
        DataLayer["Data Layer"]
        StateManagement["State Management"]
        
        ReactApp --> Routing
        ReactApp --> Components
        ReactApp --> DataLayer
        ReactApp --> StateManagement
        
        subgraph "Routing"
            Router["BrowserRouter"]
            Routes["AppRoutes"]
            ErrorPages["ErrorPages"]
            
            Router --> Routes
            Router --> ErrorPages
        end
        
        subgraph "UI Components"
            CoreComponents["Core Components"]
            Pages["Feature Pages"]
            Forms["Form Components"]
            
            CoreComponents --> Pages
            CoreComponents --> Forms
        end
        
        subgraph "Data Layer"
            ReactQuery["TanStack Query"]
            APIClients["API Clients"]
            DataQueries["Feature-Specific Queries"]
            
            ReactQuery --> APIClients
            ReactQuery --> DataQueries
        end
        
        subgraph "State Management"
            ContextProviders["Context Providers"]
            Hooks["Custom Hooks"]
            LocalState["Component State"]
            
            ContextProviders --> Hooks
            Hooks --> LocalState
        end
    end

    subgraph "Backend Services"
        ServerAPI["GitpodServerImpl"]
        WorkspaceManager["WorkspaceManager"]
        OrgServices["Organization Services"]
    end
    
    DataLayer <--> ServerAPI
    DataLayer <--> WorkspaceManager
    DataLayer <--> OrgServices
```

Sources: [components/dashboard/src/App.tsx:7-101](components/dashboard/src/App.tsx:7-101), [components/dashboard/src/app/AppRoutes.tsx:7-274](components/dashboard/src/app/AppRoutes.tsx:7-274)

## Core Application Structure

The application is organized into several layers, starting with the initialization and bootstrapping in the main application components, which set up the necessary providers and render the root components.

### Main Application Component

The main `App` component handles authentication flow and data loading before rendering the appropriate UI:

```mermaid
flowchart TB
    subgraph "App Component Flow"
        App["App Component"]
        UserLoader["useUserLoader()"]
        OrgLoader["useCurrentOrg()"]
        Loading["AppLoading"]
        Auth["Authentication Check"]
        AppBlockingFlows["AppBlockingFlows"]
        AppRoutes["AppRoutes"]
        Login["Login Component"]
        
        App --> UserLoader
        App --> OrgLoader
        UserLoader --> Loading
        Loading --> Auth
        
        Auth -->|"User Authenticated"| AppBlockingFlows
        Auth -->|"Not Authenticated"| Login
        
        AppBlockingFlows --> AppRoutes
    end
```

Sources: [components/dashboard/src/App.tsx:25-90](components/dashboard/src/App.tsx:25-90)

### Root Application Router

The `RootAppRouter` component serves as the top-level router that handles error pages and the main application routes:

```mermaid
flowchart TD
    subgraph "Root Router Structure"
        RootRouter["RootAppRouter"]
        Switch["Switch Component"]
        ErrorRoute["Route path='/error'"]
        AppRoute["Route path='*'"]
        
        RootRouter --> Switch
        Switch --> ErrorRoute
        Switch --> AppRoute
        
        ErrorRoute --> ErrorPages["ErrorPages Component"]
        AppRoute --> App["App Component"]
    end
```

Sources: [components/dashboard/src/App.tsx:92-100](components/dashboard/src/App.tsx:92-100)

### Routing System

The application uses React Router for navigation and is structured with nested routes. The `AppRoutes` component defines the main application routes and handles redirects for legacy paths.

```mermaid
flowchart TD
    subgraph "AppRoutes Structure"
        AppRoutes["AppRoutes Component"]
        Switch1["Outer Switch"]
        NewRoute["Route path='/new'"]
        ContainerRoute["Route path='*'"]
        
        AppRoutes --> Switch1
        Switch1 --> NewRoute
        Switch1 --> ContainerRoute
        
        NewRoute --> CreateWorkspacePage["CreateWorkspacePage"]
        
        ContainerRoute --> Container["Container div"]
        Container --> Menu["Menu Component"]
        Container --> AppNotifications["AppNotifications"]
        Container --> Switch2["Inner Switch"]
        
        subgraph "Inner Routes"
            WorkspacesRoute["Route path='/workspaces'"]
            SettingsRoutes["User Settings Routes"]
            AdminRoutes["Admin Routes"]
            TeamRoutes["Team Routes"]
            RepositoriesRoutes["Repositories Routes"]
            PrebuildsRoutes["Prebuilds Routes"]
            RedirectRoutes["Legacy Redirects"]
            
            Switch2 --> WorkspacesRoute
            Switch2 --> SettingsRoutes
            Switch2 --> AdminRoutes
            Switch2 --> TeamRoutes
            Switch2 --> RepositoriesRoutes
            Switch2 --> PrebuildsRoutes
            Switch2 --> RedirectRoutes
        end
    end
```

Sources: [components/dashboard/src/app/AppRoutes.tsx:83-274](components/dashboard/src/app/AppRoutes.tsx:83-274)

## UI Component System

The frontend uses a combination of custom UI components and the PodKit component library to build its interface. Most components are located in the `components/dashboard/src/components` directory, with feature-specific components organized in their respective feature directories.

### Component Hierarchy

```mermaid
flowchart TD
    subgraph "UI Component System"
        BaseComponents["Base Components"]
        FeatureComponents["Feature Components"]
        Pages["Page Components"]
        
        BaseComponents --> FeatureComponents
        FeatureComponents --> Pages
        BaseComponents --> Pages
        
        subgraph "Base Components"
            PodkitComponents["PodKit Components\n(@podkit/*)"]
            Buttons["Buttons\n(Button, LinkButton)"]
            Forms["Form Elements\n(InputField, TextInputField, Switch)"]
            Layout["Layout Components\n(Menu, AppNotifications)"]
            Feedback["Feedback Components\n(Alert, Toast, Modal)"]
            Typography["Typography\n(Heading1, Heading2, Subheading)"]
        end
        
        subgraph "Feature Components"
            WorkspaceComponents["Workspace Components"]
            TeamComponents["Team Components"]
            UserComponents["User Components"]
            LoginComponents["Login Components"]
            NotificationComponents["Notification Components"]
        end
        
        subgraph "Pages"
            CreateWorkspace["CreateWorkspacePage"]
            StartWorkspace["StartWorkspace"] 
            TeamSettings["TeamSettings"]
            Login["Login"]
            AppRoutes["AppRoutes"]
        end
    end
```

Sources: [components/dashboard/src/components/PillLabel.tsx:1-34](components/dashboard/src/components/PillLabel.tsx:1-34), [components/dashboard/src/components/LinkButton.tsx:1-47](components/dashboard/src/components/LinkButton.tsx:1-47), [components/dashboard/src/teams/TeamSettings.tsx:11-478](components/dashboard/src/teams/TeamSettings.tsx:11-478), [components/dashboard/src/Login.tsx:7-494](components/dashboard/src/Login.tsx:7-494)

### Key UI Patterns

The UI follows these consistent patterns:

1. **Component-based architecture**: Each feature is composed of smaller, reusable components
2. **Composition over inheritance**: Components are composed together rather than extended
3. **Controlled components**: Form inputs are controlled via React state
4. **Responsive design**: UI adapts to different screen sizes using Tailwind CSS classes
5. **Context-based theming**: Dark/light mode support via ThemeContext
6. **PodKit integration**: Leveraging the PodKit component library for consistent UI elements

Sources: [components/dashboard/src/App.tsx:31-48](components/dashboard/src/App.tsx:31-48), [components/dashboard/src/components/PillLabel.tsx:8-16](components/dashboard/src/components/PillLabel.tsx:8-16), [components/dashboard/src/Login.tsx:132-148](components/dashboard/src/Login.tsx:132-148)

## State Management and Data Fetching

Gitpod's frontend uses a combination of approaches for state management:

### State Management Architecture

```mermaid
flowchart TD
    subgraph "State Management"
        GlobalState["Global Application State"]
        FeatureState["Feature-Specific State"]
        ComponentState["Component-Local State"]
        
        GlobalState --> FeatureState
        FeatureState --> ComponentState
        
        subgraph "Global State"
            UserContext["UserContext\n(Authentication & User Data)"]
            ThemeContext["ThemeContext\n(UI Theme Settings)"]
            ToastContext["ToastContext\n(Notification System)"]
        end
        
        subgraph "Feature State"
            OrgQueries["Organization Queries\n(useCurrentOrg)"]
            WorkspaceQueries["Workspace Queries"]
            SettingsQueries["Settings Queries\n(useOrgSettingsQuery)"]
            FFQueries["Feature Flag Queries\n(useFeatureFlag)"]
            BillingQueries["Billing Queries\n(useOrgBillingMode)"]
        end
        
        subgraph "Data Fetching"
            TanStackQuery["TanStack Query"]
            APIClients["API Clients\n(userClient, organizationClient)"]
            CustomHooks["Custom Query Hooks"]
            
            TanStackQuery --> APIClients
            TanStackQuery --> CustomHooks
        end
    end
```

Sources: [components/dashboard/src/App.tsx:10-31](components/dashboard/src/App.tsx:10-31), [components/dashboard/src/AppNotifications.tsx:7-22](components/dashboard/src/AppNotifications.tsx:7-22), [components/dashboard/src/teams/TeamSettings.tsx:28-31](components/dashboard/src/teams/TeamSettings.tsx:28-31)

### Key Context Providers and Hooks

- **UserContext**: Manages user authentication state and profile information
- **ThemeContext**: Handles light/dark theme preference with `isDark` and `setIsDark` values
- **ToastContext**: Provides toast notification functionality
- **useCurrentOrg**: Hook to access the current organization data
- **useFeatureFlag**: Hook to check if a feature flag is enabled

### Data Fetching Patterns

The application uses TanStack Query (React Query) for data fetching, with custom hooks for specific data requirements:

```mermaid
flowchart LR
    subgraph "Data Fetching Pattern"
        Component["React Component"]
        QueryHook["Custom Query Hook\n(e.g., useCurrentOrg)"]
        ReactQuery["TanStack Query\n(useQuery)"]
        APIClient["API Client\n(e.g., organizationClient)"]
        Backend["Backend API"]
        
        Component -->|"Calls"| QueryHook
        QueryHook -->|"Uses"| ReactQuery
        ReactQuery -->|"Calls"| APIClient
        APIClient -->|"Requests"| Backend
        Backend -->|"Responds"| APIClient
        APIClient -->|"Returns"| ReactQuery
        ReactQuery -->|"Caches & Returns"| QueryHook
        QueryHook -->|"Returns data, isLoading, error"| Component
    end
```

Sources: [components/dashboard/src/data/organizations/orgs-query.ts](components/dashboard/src/data/organizations/orgs-query.ts), [components/dashboard/src/service/public-api.ts](components/dashboard/src/service/public-api.ts)

## Key Frontend Features

The frontend implements several key features, each with its own set of components and state management.

### Authentication and Login Flow

The login flow is a critical part of the application, handling user authentication and redirects:

```mermaid
flowchart TB
    subgraph "Login Flow"
        Login["Login Component"]
        LoginContent["LoginContent"]
        AuthProviders["Auth Provider Buttons"]
        SSOLogin["SSOLoginForm"]
        OpenLogin["openLogin() Function"]
        AuthorizeWindow["openAuthorizeWindow()"]
        UpdateUser["updateUser() Function"]
        
        Login --> LoginContent
        LoginContent --> AuthProviders
        LoginContent --> SSOLogin
        
        AuthProviders -->|"Click"| OpenLogin
        SSOLogin -->|"Submit"| AuthorizeWindow
        
        AuthorizeWindow -->|"Success"| UpdateUser
        UpdateUser -->|"Set User"| Redirect["Redirect to Dashboard"]
    end
```

Sources: [components/dashboard/src/Login.tsx:65-126](components/dashboard/src/Login.tsx:65-126), [components/dashboard/src/Login.tsx:210-251](components/dashboard/src/Login.tsx:210-251)

### Workspace Management

The workspace creation and management flow is one of the most important features:

```mermaid
flowchart TB
    subgraph "Workspace Creation and Starting Flow"
        CreateWS["CreateWorkspacePage"]
        AppRoutes["AppRoutes Component"]
        StartWS["StartWorkspace Component"]
        StartPage["StartPage Component"]
        
        AppRoutes -->|"Route /new"| CreateWS
        AppRoutes -->|"Route /start"| StartWS
        
        subgraph "StartWorkspace Flow"
            StartWS --> StartPage
            StartPage -->|"Phase: Checking"| Checking["Checking Phase"]
            StartPage -->|"Phase: Preparing"| Preparing["Preparing Phase"]
            StartPage -->|"Phase: Creating"| Creating["Creating Phase"]
            StartPage -->|"Phase: Starting"| Starting["Starting Phase"]
            StartPage -->|"Phase: Running"| Running["Running Phase"]
            StartPage -->|"Phase: IdeReady"| IdeReady["IDE Ready Phase"]
            
            IdeReady -->|"Redirect"| IDE["IDE Interface"]
        end
    end
```

Sources: [components/dashboard/src/app/AppRoutes.tsx:122-122](components/dashboard/src/app/AppRoutes.tsx:122-122), [components/dashboard/src/start/StartPage.tsx:21-97](components/dashboard/src/start/StartPage.tsx:21-97)

### Team and Organization Settings

The team settings page allows organization owners to configure various aspects of their organization:

```mermaid
flowchart TD
    subgraph "Team Settings"
        TeamSettings["TeamSettings Component"]
        OrgSettingsPage["OrgSettingsPage"]
        
        TeamSettings --> OrgSettingsPage
        
        subgraph "Settings Sections"
            GeneralSection["General Settings"]
            DefaultRoleSection["Default Role Settings"]
            WorkspaceImagesSection["Workspace Images Settings"]
            DockerRegistrySection["Docker Registry Authentication"]
            InsightsSection["Insights Settings"]
            DeleteOrgSection["Delete Organization"]
            
            OrgSettingsPage --> GeneralSection
            OrgSettingsPage --> DefaultRoleSection
            OrgSettingsPage --> WorkspaceImagesSection
            OrgSettingsPage --> DockerRegistrySection
            OrgSettingsPage --> InsightsSection
            OrgSettingsPage --> DeleteOrgSection
        end
        
        subgraph "Data Management"
            UpdateOrgMutation["useUpdateOrgMutation"]
            UpdateSettingsMutation["useUpdateOrgSettingsMutation"]
            OrgSettingsQuery["useOrgSettingsQuery"]
            
            GeneralSection --> UpdateOrgMutation
            DefaultRoleSection --> UpdateSettingsMutation
            WorkspaceImagesSection --> UpdateSettingsMutation
            InsightsSection --> UpdateSettingsMutation
        end
    end
```

Sources: [components/dashboard/src/teams/TeamSettings.tsx:41-334](components/dashboard/src/teams/TeamSettings.tsx:41-334)

## Notifications and Alerts System

The application includes a comprehensive notification system to inform users about important updates, warnings, and system status.

```mermaid
flowchart TD
    subgraph "Notification System"
        AppNotifications["AppNotifications Component"]
        TopNotification["topNotification State"]
        NotificationTypes["Notification Types"]
        Alert["Alert Component"]
        Toast["Toast Component"]
        
        AppNotifications --> TopNotification
        TopNotification --> Alert
        
        subgraph "Notification Types"
            PrivacyPolicy["UPDATED_PRIVACY_POLICY"]
            GitpodFlex["GITPOD_FLEX_INTRODUCTION"]
            InvalidBilling["INVALID_BILLING_ADDRESS"]
            GitpodClassic["GITPOD_CLASSIC_SUNSET"]
            MaintenanceBanner["MaintenanceModeBanner"]
            MaintenanceNotification["MaintenanceNotificationBanner"]
        end
        
        subgraph "Notification Storage"
            LocalStorage["localStorage"]
            DismissedNotifications["KEY_APP_DISMISSED_NOTIFICATIONS"]
            
            AppNotifications -->|"Read/Write"| LocalStorage
            LocalStorage -->|"Store"| DismissedNotifications
        end
    end
```

Sources: [components/dashboard/src/AppNotifications.tsx:164-281](components/dashboard/src/AppNotifications.tsx:164-281), [components/dashboard/src/components/toasts/Toasts.tsx](components/dashboard/src/components/toasts/Toasts.tsx)

## Analytics and Tracking

The frontend includes analytics tracking to monitor user interactions and feature usage:

```mermaid
flowchart TD
    subgraph "Analytics System"
        TrackEvent["trackEvent() Function"]
        TrackButtonOrAnchor["trackButtonOrAnchor() Function"]
        TrackPathChange["trackPathChange() Function"]
        TrackLocation["trackLocation() Function"]
        SendTrackEvent["sendTrackEvent() Function"]
        SendAnalytics["sendAnalytics() Function"]
        
        TrackEvent --> SendTrackEvent
        TrackButtonOrAnchor --> SendTrackEvent
        TrackPathChange --> SendTrackEvent
        TrackLocation --> SendAnalytics
        SendTrackEvent --> SendAnalytics
        
        SendAnalytics -->|"POST Request"| AnalyticsEndpoint["/_analytics/ Endpoint"]
        
        subgraph "Event Types"
            InviteUrl["invite_url_requested"]
            OrgAuth["organisation_authorised"]
            Feedback["feedback_submitted"]
            PolicyUpdate["privacy_policy_update_accepted"]
            CoachmarkDismissed["coachmark_dismissed"]
            ModalDismiss["modal_dismiss"]
            IDEConfig["ide_configuration_changed"]
            StatusRendered["status_rendered"]
            ErrorRendered["error_rendered"]
            VideoClicked["video_clicked"]
            WaitlistJoined["waitlist_joined"]
        end
    end
```

Sources: [components/dashboard/src/Analytics.tsx:142-301](components/dashboard/src/Analytics.tsx:142-301), [components/server/src/analytics.ts:14-165](components/server/src/analytics.ts:14-165)

## Integration with Backend Services

The frontend communicates with backend services through a combination of API clients and WebSocket connections.

```mermaid
flowchart LR
    subgraph "Frontend"
        APIClients["API Clients"]
        Mutations["Mutation Hooks"]
        Queries["Query Hooks"]
        WSListeners["WebSocket Listeners"]
    end
    
    subgraph "Backend Services"
        GitpodServer["GitpodServerImpl"]
        WorkspaceManager["WorkspaceManager"]
        PublicAPI["Public API"]
        AuthService["Auth Service"]
    end
    
    APIClients --> GitpodServer
    APIClients --> PublicAPI
    Mutations --> GitpodServer
    Mutations --> PublicAPI
    Queries --> GitpodServer
    Queries --> PublicAPI
    WSListeners <--> GitpodServer
    WSListeners <--> WorkspaceManager
```

Sources: [components/dashboard/src/service/service.ts](components/dashboard/src/service/service.ts), [components/dashboard/src/service/public-api.ts](components/dashboard/src/service/public-api.ts)

## Styling and Theming

The application uses a combination of Tailwind CSS for utility-based styling and supports light and dark themes through a theme context.

```mermaid
flowchart TD
    subgraph "Styling System"
        ThemeContext["ThemeContext"]
        TailwindCSS["Tailwind CSS"]
        ComponentStyles["Component-specific Styles"]
        
        ThemeContext -->|"isDark: true/false"| TailwindCSS
        TailwindCSS --> ComponentStyles
        
        subgraph "Theme Toggle"
            ThemeToggle["Theme Toggle (Ctrl+⌘+Shift+M)"]
            ThemeContext <-->|"setIsDark()"| ThemeToggle
        end
    end
```

Sources: [components/dashboard/src/App.tsx:31-48](components/dashboard/src/App.tsx:31-48), [components/dashboard/package.json:61-69](components/dashboard/package.json:61-69)

## Feature Flags

The application uses feature flags to enable or disable features based on various conditions:

```typescript
const featureFlags = {
    oidcServiceEnabled: false,
    orgGitAuthProviders: true,
    userGitAuthProviders: false,
    gitpod_desktop_use_local_ssh_proxy: false,
    enabledOrbitalDiscoveries: "",
    dataops: false,
    enable_multi_org: false,
    showBrowserExtensionPromotion: false,
    enable_experimental_jbtb: false,
    enabled_configuration_prebuild_full_clone: false,
    enterprise_onboarding_enabled: false,
    commit_annotation_setting_enabled: false,
};
```

Feature flags are accessed via a custom hook:

```typescript
export const useFeatureFlag = <K extends keyof FeatureFlags>(featureFlag: K): FeatureFlags[K] | boolean => {
    // Implementation fetches flag values based on user and organization context
};
```

Sources: [components/dashboard/src/data/featureflag-query.ts:13-57](components/dashboard/src/data/featureflag-query.ts:13-57)

## Conclusion

The Gitpod frontend is a comprehensive React application that provides a user-friendly interface for managing workspaces, organizations, and user settings. It follows modern React patterns and best practices, with a clear separation of concerns between UI components, data fetching, and state management. The component-based architecture allows for reusability and maintainability, while the use of TanStack Query simplifies data fetching and caching.

The frontend integrates seamlessly with the backend services through a combination of API clients and WebSocket connections, providing real-time updates and a responsive user experience. The system is also designed to be extensible through feature flags, allowing for easy addition or removal of features.

---

# Page: Dashboard Application

# Dashboard Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [README.md](README.md)
- [components/dashboard/src/Analytics.tsx](components/dashboard/src/Analytics.tsx)
- [components/dashboard/src/App.tsx](components/dashboard/src/App.tsx)
- [components/dashboard/src/AppNotifications.tsx](components/dashboard/src/AppNotifications.tsx)
- [components/dashboard/src/Login.tsx](components/dashboard/src/Login.tsx)
- [components/dashboard/src/OnaRightPanel.tsx](components/dashboard/src/OnaRightPanel.tsx)
- [components/dashboard/src/app/AppRoutes.tsx](components/dashboard/src/app/AppRoutes.tsx)
- [components/dashboard/src/components/DateSelector.tsx](components/dashboard/src/components/DateSelector.tsx)
- [components/dashboard/src/components/LinkButton.tsx](components/dashboard/src/components/LinkButton.tsx)
- [components/dashboard/src/components/Loader.tsx](components/dashboard/src/components/Loader.tsx)
- [components/dashboard/src/components/PillLabel.tsx](components/dashboard/src/components/PillLabel.tsx)
- [components/dashboard/src/icons/Spinner.svg](components/dashboard/src/icons/Spinner.svg)
- [components/dashboard/src/icons/gitpod.svg](components/dashboard/src/icons/gitpod.svg)
- [components/dashboard/src/images/ona-application.webp](components/dashboard/src/images/ona-application.webp)
- [components/dashboard/src/images/ona-wordmark.svg](components/dashboard/src/images/ona-wordmark.svg)
- [components/dashboard/src/projects/projects.routes.ts](components/dashboard/src/projects/projects.routes.ts)
- [components/dashboard/src/start/OnaBanner.tsx](components/dashboard/src/start/OnaBanner.tsx)
- [components/dashboard/src/start/StartPage.tsx](components/dashboard/src/start/StartPage.tsx)
- [components/dashboard/src/teams/TeamSettings.tsx](components/dashboard/src/teams/TeamSettings.tsx)
- [components/dashboard/src/workspaces/BlogBanners.tsx](components/dashboard/src/workspaces/BlogBanners.tsx)
- [components/dashboard/src/workspaces/workspaces.routes.ts](components/dashboard/src/workspaces/workspaces.routes.ts)
- [components/server/src/analytics.ts](components/server/src/analytics.ts)

</details>



## Purpose and Scope

The Dashboard Application is the main React-based frontend interface for Gitpod, providing users with workspace management, account settings, organization administration, and project configuration capabilities. This document covers the client-side application structure, routing, authentication flows, and core UI components.

For server-side API integration, see [GitpodServerImpl and Core Services](#2.1). For workspace creation and management backend logic, see [Workspace Manager Service](#3.1).

## Application Architecture

The dashboard follows a React single-page application (SPA) architecture with lazy-loaded routes, centralized state management via React Query, and TypeScript for type safety. The application is structured around authenticated user sessions with organization-based access control.

### High-Level Component Hierarchy

```mermaid
graph TB
    RootAppRouter["RootAppRouter"] --> ErrorPages["ErrorPages (/error routes)"]
    RootAppRouter --> App["App (main app)"]
    
    App --> AppLoading["AppLoading (loading states)"]
    App --> Login["Login (authentication)"]
    App --> AppBlockingFlows["AppBlockingFlows (onboarding)"]
    App --> AppRoutes["AppRoutes (main routes)"]
    
    AppRoutes --> Menu["Menu (navigation)"]
    AppRoutes --> AppNotifications["AppNotifications (system banners)"]
    AppRoutes --> LazyRoutes["Lazy-loaded route components"]
    
    LazyRoutes --> Workspaces["Workspaces"]
    LazyRoutes --> CreateWorkspacePage["CreateWorkspacePage"]
    LazyRoutes --> UserSettings["User Settings Pages"]
    LazyRoutes --> TeamManagement["Team Management Pages"]
    LazyRoutes --> AdminPages["Admin Pages"]
    
    subgraph "Authentication Flow"
        Login --> AuthProviders["Auth Provider Integration"]
        Login --> SSOLoginForm["SSOLoginForm"]
        Login --> OAuthClientApproval["OAuthClientApproval"]
    end
    
    subgraph "State Management"
        ReactQuery["React Query (data fetching)"]
        UserContext["UserContext (current user)"]
        ThemeContext["ThemeContext (UI theme)"]
        OrganizationContext["Organization queries"]
    end
```

Sources: [components/dashboard/src/App.tsx:25-100](), [components/dashboard/src/app/AppRoutes.tsx:84-274](), [components/dashboard/src/Login.tsx:65-126]()

### Authentication and Session Management

The dashboard implements a multi-step authentication flow that handles various OAuth providers and enterprise SSO configurations.

```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant App as "App Component"
    participant Login as "Login Component"
    participant AuthProvider as "OAuth Provider"
    participant GitpodServer as "GitpodServerImpl"
    participant UserLoader as "useUserLoader Hook"
    
    User->>App: "Load Dashboard"
    App->>UserLoader: "Check authentication"
    
    alt User Not Authenticated
        App->>Login: "Render Login"
        Login->>User: "Show auth providers"
        User->>Login: "Select provider"
        Login->>AuthProvider: "openAuthorizeWindow()"
        AuthProvider->>Login: "Authorization callback"
        Login->>GitpodServer: "Verify authentication"
        GitpodServer->>Login: "User data + session"
        Login->>App: "markLoggedIn() + setUser()"
    end
    
    alt User Authenticated
        App->>UserLoader: "Load current user"
        UserLoader->>GitpodServer: "getAuthenticatedUser()"
        GitpodServer->>UserLoader: "User data"
        App->>App: "Load organizations"
        App->>AppRoutes: "Render main app"
    end
```

Sources: [components/dashboard/src/Login.tsx:229-251](), [components/dashboard/src/hooks/use-user-loader.tsx](), [components/dashboard/src/App.tsx:26-88]()

## Routing System

The dashboard uses React Router with a two-tier routing system: top-level error handling and main application routes with lazy loading for performance optimization.

### Route Structure

| Route Pattern | Component | Purpose |
|---------------|-----------|---------|
| `/error/*` | `ErrorPages` | Addressable error pages |
| `/new` | `CreateWorkspacePage` | Workspace creation |
| `/workspaces` | `Workspaces` | Workspace management |
| `/settings/*` | User settings pages | Account configuration |
| `/members` | `Members` | Organization member management |
| `/repositories` | `ConfigurationListPage` | Project configuration |
| `/admin/*` | Admin pages | System administration |

### Lazy Loading Implementation

```mermaid
graph LR
    AppRoutes["AppRoutes"] --> LazyImports["React.lazy() imports"]
    LazyImports --> SuspenseBoundary["Suspense fallback"]
    SuspenseBoundary --> ComponentLoad["Component loading"]
    ComponentLoad --> ComponentRender["Component render"]
    
    subgraph "Lazy Components"
        Workspaces["Workspaces (webpackPrefetch)"]
        Account["Account settings"]
        TeamSettings["Team management"]
        AdminPages["Admin functionality"]
    end
```

Sources: [components/dashboard/src/app/AppRoutes.tsx:42-82](), [components/dashboard/src/app/AppRoutes.tsx:145-216]()

### Route Redirection Logic

The application handles several types of route redirections:

- Legacy route redirections (e.g., `/account` → `/settings/account`)
- Organization-based redirections
- Workspace creation shorthand URLs
- Default route handling for authenticated users

Sources: [components/dashboard/src/app/AppRoutes.tsx:175-251]()

## Component Structure and State Management

### Core Hooks and Context

The dashboard uses React hooks and context for state management alongside React Query for server state:

```mermaid
graph TB
    UserContext["UserContext"] --> useCurrentUser["useCurrentUser()"]
    OrganizationContext["Organization Queries"] --> useCurrentOrg["useCurrentOrg()"]
    OrganizationContext --> useIsOwner["useIsOwner()"]
    
    ReactQuery["React Query"] --> ServerState["Server state caching"]
    ReactQuery --> Mutations["Data mutations"]
    ReactQuery --> Invalidation["Cache invalidation"]
    
    ThemeContext["ThemeContext"] --> useTheme["useTheme()"]
    
    AnalyticsTracking["Analytics Tracking"] --> useAnalyticsTracking["useAnalyticsTracking()"]
    AnalyticsTracking --> trackEvent["trackEvent()"]
    
    subgraph "Data Fetching Patterns"
        QueryHooks["useQuery hooks"]
        MutationHooks["useMutation hooks"]
        QueryInvalidation["Query invalidation"]
    end
```

Sources: [components/dashboard/src/user-context.tsx](), [components/dashboard/src/data/organizations/orgs-query.tsx](), [components/dashboard/src/theme-context.tsx]()

### Menu and Navigation

The `Menu` component provides the main navigation structure, appearing on all authenticated routes except workspace creation:

```mermaid
graph LR
    Menu["Menu Component"] --> WorkspaceItems["Workspace navigation"]
    Menu --> SettingsItems["Settings navigation"]
    Menu --> OrganizationItems["Organization navigation"]
    Menu --> AdminItems["Admin navigation (conditional)"]
    
    Menu --> UserProfile["User profile dropdown"]
    Menu --> OrganizationSelector["Organization selector"]
    Menu --> QuickActions["Quick action buttons"]
```

Sources: [components/dashboard/src/menu/Menu.tsx](), [components/dashboard/src/app/AppRoutes.tsx:125]()

## Notifications and System Messaging

The `AppNotifications` component manages system-wide messaging including feature announcements, policy updates, and maintenance notifications.

### Notification Types and Priority

```mermaid
graph TB
    AppNotifications["AppNotifications"] --> NotificationCheck["Notification evaluation"]
    
    NotificationCheck --> PrivacyPolicy["Privacy policy updates"]
    NotificationCheck --> BillingValidation["Billing address validation"]
    NotificationCheck --> FeatureAnnouncements["Feature announcements"]
    NotificationCheck --> MaintenanceNotices["Maintenance notifications"]
    
    subgraph "Notification Behavior"
        PreventDismiss["Prevent dismiss (critical)"]
        LocalStorageDismiss["Local storage dismissal"]
        UserProfileDismiss["User profile dismissal"]
    end
    
    subgraph "Gitpod.io Specific"
        GitpodClassicSunset["Gitpod Classic sunset notice"]
        OnaPromotion["Ona product promotion"]
        FlexIntroduction["Gitpod Flex introduction"]
    end
```

Sources: [components/dashboard/src/AppNotifications.tsx:38-241]()

### Notification Dismissal Patterns

The application uses different dismissal strategies depending on notification importance:

| Notification Type | Dismissal Method | Storage Location |
|------------------|------------------|------------------|
| Privacy Policy Update | User profile update | Server-side user data |
| Feature Announcements | Local storage | Browser localStorage |
| Billing Warnings | Non-dismissible | N/A |
| Maintenance Notices | Component state | Session-only |

Sources: [components/dashboard/src/AppNotifications.tsx:242-330]()

## Analytics and User Tracking

The dashboard implements comprehensive analytics tracking for user interactions and application usage patterns.

### Event Tracking Architecture

```mermaid
graph TB
    UserInteraction["User Interactions"] --> TrackEvent["trackEvent()"]
    TrackEvent --> Analytics["Analytics.tsx"]
    
    Analytics --> ButtonTracking["Button/Anchor tracking"]
    Analytics --> PathTracking["Path change tracking"]
    Analytics --> EventTracking["Custom event tracking"]
    
    subgraph "Event Types"
        WorkspaceEvents["Workspace creation/management"]
        SettingsEvents["Settings changes"]
        AuthEvents["Authentication events"]
        FeatureEvents["Feature interaction"]
    end
    
    subgraph "Analytics Pipeline"
        ClientSide["Client-side tracking"]
        ServerSide["Server-side analytics"]
        AnonymousId["Anonymous ID management"]
        ConsentManagement["Cookie consent"]
    end
    
    Analytics --> ServerAnalytics["/_analytics/ endpoint"]
    ServerAnalytics --> AnalyticsWriter["IAnalyticsWriter"]
```

Sources: [components/dashboard/src/Analytics.tsx:142-282](), [components/server/src/analytics.ts:14-165]()

### Event Tracking Implementation

The analytics system automatically tracks button clicks and navigation events while providing manual tracking for custom events:

```typescript
// Automatic tracking via data attributes
<button data-analytics='{"button_type": "primary", "label": "Create Workspace"}'>

// Manual event tracking
trackEvent("workspace_class_changed", { 
    workspaceClass: "large" 
});
```

Sources: [components/dashboard/src/Analytics.tsx:183-236]()

## Integration Points

### Service Layer Integration

The dashboard integrates with backend services through a service layer that abstracts API calls:

```mermaid
graph LR
    DashboardComponents["Dashboard Components"] --> ServiceLayer["Service Layer"]
    ServiceLayer --> GitpodServerImpl["GitpodServerImpl"]
    ServiceLayer --> PublicAPI["Public API (gRPC)"]
    ServiceLayer --> WebSocketManager["WebSocket connections"]
    
    subgraph "Service Clients"
        GitpodService["getGitpodService()"]
        UserClient["userClient"]
        OrganizationClient["organizationClient"]
        WorkspaceClient["workspaceClient"]
    end
```

Sources: [components/dashboard/src/service/service.ts](), [components/dashboard/src/service/public-api.ts]()

### Real-time Updates

The dashboard maintains WebSocket connections for real-time workspace status updates and system notifications, coordinated through the main `GitpodServerImpl` backend service.

Sources: [components/dashboard/src/hooks/use-analytics-tracking.tsx](), [components/dashboard/src/data/]()

---

# Page: Workspace Creation Flow

# Workspace Creation Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/dashboard/src/OauthClientApproval.tsx](components/dashboard/src/OauthClientApproval.tsx)
- [components/dashboard/src/components/IdeOptions.tsx](components/dashboard/src/components/IdeOptions.tsx)
- [components/dashboard/src/components/RepositoryFinder.tsx](components/dashboard/src/components/RepositoryFinder.tsx)
- [components/dashboard/src/components/SelectIDEComponent.tsx](components/dashboard/src/components/SelectIDEComponent.tsx)
- [components/dashboard/src/components/SelectWorkspaceClassComponent.tsx](components/dashboard/src/components/SelectWorkspaceClassComponent.tsx)
- [components/dashboard/src/components/WorkspaceClassesOptions.tsx](components/dashboard/src/components/WorkspaceClassesOptions.tsx)
- [components/dashboard/src/data/featureflag-query.ts](components/dashboard/src/data/featureflag-query.ts)
- [components/dashboard/src/data/git-providers/suggested-repositories-query.ts](components/dashboard/src/data/git-providers/suggested-repositories-query.ts)
- [components/dashboard/src/data/git-providers/unified-repositories-search-query.test.ts](components/dashboard/src/data/git-providers/unified-repositories-search-query.test.ts)
- [components/dashboard/src/data/git-providers/unified-repositories-search-query.ts](components/dashboard/src/data/git-providers/unified-repositories-search-query.ts)
- [components/dashboard/src/data/ide-options/ide-options-query.ts](components/dashboard/src/data/ide-options/ide-options-query.ts)
- [components/dashboard/src/data/workspaces/workspace-classes-query.test.ts](components/dashboard/src/data/workspaces/workspace-classes-query.test.ts)
- [components/dashboard/src/data/workspaces/workspace-classes-query.ts](components/dashboard/src/data/workspaces/workspace-classes-query.ts)
- [components/dashboard/src/onboarding/StepPersonalize.tsx](components/dashboard/src/onboarding/StepPersonalize.tsx)
- [components/dashboard/src/repositories/create/AddRepositoryModal.tsx](components/dashboard/src/repositories/create/AddRepositoryModal.tsx)
- [components/dashboard/src/repositories/detail/workspaces/ConfigurationWorkspaceClassesOptions.tsx](components/dashboard/src/repositories/detail/workspaces/ConfigurationWorkspaceClassesOptions.tsx)
- [components/dashboard/src/user-settings/SelectIDE.tsx](components/dashboard/src/user-settings/SelectIDE.tsx)
- [components/dashboard/src/utils.test.ts](components/dashboard/src/utils.test.ts)
- [components/dashboard/src/utils.ts](components/dashboard/src/utils.ts)
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx](components/dashboard/src/workspaces/CreateWorkspacePage.tsx)
- [components/server/src/api/scm-service-api.ts](components/server/src/api/scm-service-api.ts)
- [components/server/src/workspace/suggested-repos-sorter.spec.ts](components/server/src/workspace/suggested-repos-sorter.spec.ts)
- [components/server/src/workspace/suggested-repos-sorter.ts](components/server/src/workspace/suggested-repos-sorter.ts)

</details>



This document outlines the user interface components and interactions for creating new workspaces in the Gitpod dashboard. The workspace creation flow handles repository selection, IDE configuration, workspace class selection, and the submission process to create and start workspaces.

## Overview

The workspace creation flow centers around the `CreateWorkspacePage` component, which orchestrates repository selection, workspace configuration, and submission. The flow supports multiple entry points and provides real-time validation and error handling.

**Core Workspace Creation UI Flow**
```mermaid
flowchart TD
    A["CreateWorkspacePage"] -->|"renders"| B["RepositoryFinder"]
    A -->|"renders"| C["SelectIDEComponent"]
    A -->|"renders"| D["SelectWorkspaceClassComponent"]
    
    B -->|"handleContextURLChange"| E["Update contextURL state"]
    C -->|"onSelectEditorChange"| F["Update selectedIde state"]
    D -->|"onSelectionChange"| G["Update selectedWsClass state"]
    
    E --> H["createWorkspace()"]
    F --> H
    G --> H
    
    H -->|"useCreateWorkspaceMutation"| I["Backend API Call"]
    I -->|"success"| J["Redirect to workspace"]
    I -->|"error"| K["ErrorMessage component"]
```

Sources:
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:69-649]()
- [components/dashboard/src/components/RepositoryFinder.tsx:72-465]()
- [components/dashboard/src/components/SelectIDEComponent.tsx:16-155]()
- [components/dashboard/src/components/SelectWorkspaceClassComponent.tsx:17-142]()

## Entry Points and Routing

The workspace creation page is accessible through the `/new` route and supports context URLs passed via URL hash fragments. The `CreateWorkspacePage` component handles context URL parsing from `location.hash` to pre-populate repository selection.

**Route Configuration and Context URL Handling**
```mermaid
flowchart TD
    A["Browser Navigation"] -->|"/new"| B["CreateWorkspacePage"]
    A -->|"/new#https://github.com/org/repo"| B
    
    B -->|"location.hash"| C["StartWorkspaceOptions.parseContextUrl()"]
    C -->|"contextURL"| D["setContextURL state"]
    D -->|"contextURL"| E["RepositoryFinder"]
    E -->|"pre-populated"| F["Repository Selection UI"]
    
    B -->|"useEffect"| G["setContextURL(parseContextUrl(location.hash))"]
    G -->|"hash change"| H["setSelectedProjectID(undefined)"]
```

The component listens for hash changes and updates the context URL accordingly:

| State Variable | Purpose | Source |
|---|---|---|
| `contextURL` | Repository URL from hash or user selection | `location.hash` parsing |
| `selectedProjectID` | Configuration ID for selected project | `RepositoryFinder` selection |
| `nextLoadOption` | Controls loading sequence | Internal state machine |

Sources:
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:119-130]()
- [components/dashboard/src/start/start-workspace-options.ts:1-50]()

## Organization Context and Data Dependencies

The `CreateWorkspacePage` relies on organization context for workspace creation, billing validation, and configuration restrictions. The component uses several data hooks to fetch organization-specific settings.

**Organization Context Data Flow**
```mermaid
flowchart TD
    A["useCurrentOrg()"] -->|"currentOrg"| B["CreateWorkspacePage"]
    A -->|"organizationId"| C["createWorkspace metadata"]
    
    B -->|"useOrgSettingsQuery()"| D["Organization Settings"]
    D -->|"roleRestrictions"| E["Repository Access Control"]
    D -->|"pinnedEditorVersions"| F["IDE Version Constraints"]
    
    B -->|"useMemberRole()"| G["User Role in Org"]
    G -->|"START_ARBITRARY_REPOS"| H["onlyConfigurations prop"]
    
    C -->|"opts.metadata.organizationId"| I["CreateAndStartWorkspaceRequest"]
```

Key organization-dependent restrictions:

| Component | Org Setting | Effect |
|---|---|---|
| `RepositoryFinder` | `roleRestrictions` | Limits to configured repos only |
| `SelectIDEComponent` | `pinnedEditorVersions` | Restricts IDE versions |
| `SelectWorkspaceClassComponent` | `allowedWorkspaceClasses` | Limits workspace class options |

Sources:
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:72-73]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:113-114]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:267-295]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:570-578]()

## CreateWorkspacePage Component Architecture

The `CreateWorkspacePage` component manages workspace creation state and coordinates between repository selection, IDE configuration, and workspace class selection components. It uses the dirty state pattern to track user modifications and applies remembered preferences.

**Component State and Data Dependencies**
```mermaid
classDiagram
    class CreateWorkspacePage {
        +contextURL: string
        +selectedProjectID: string
        +selectedIde: string
        +selectedWsClass: string
        +autostart: boolean
        +useLatestIde: boolean
        +preferToolbox: boolean
        +useDirtyState()
        +handleContextURLChange()
        +onSelectEditorChange()
        +createWorkspace()
        +storeAutoStartOptions()
    }
    
    CreateWorkspacePage --> RepositoryFinder: renders
    CreateWorkspacePage --> SelectIDEComponent: renders
    CreateWorkspacePage --> SelectWorkspaceClassComponent: renders
    CreateWorkspacePage --> useWorkspaceContext: uses
    CreateWorkspacePage --> useCreateWorkspaceMutation: uses
    CreateWorkspacePage --> useAllowedWorkspaceEditorsMemo: uses
    CreateWorkspacePage --> useAllowedWorkspaceClassesMemo: uses
    
    class RepositoryFinder {
        +selectedContextURL: string
        +selectedConfigurationId: string
        +onChange: SuggestedRepository
        +onlyConfigurations: boolean
    }
    
    class SelectIDEComponent {
        +selectedIdeOption: string
        +useLatest: boolean
        +onSelectionChange: ide, latest
        +availableOptions: string[]
        +pinnedEditorVersions: Map
    }
    
    class SelectWorkspaceClassComponent {
        +selectedWorkspaceClass: string
        +onSelectionChange: workspaceClass
        +selectedConfigurationId: string
    }
```

**State Management with Dirty Tracking**
```mermaid
stateDiagram-v2
    [*] --> LoadingSearchParams: nextLoadOption="searchParams"
    LoadingSearchParams --> LoadingAutoStart: nextLoadOption="autoStart"
    LoadingAutoStart --> AllDone: nextLoadOption="allDone"
    
    state LoadingSearchParams {
        [*] --> ApplyURLParams
        ApplyURLParams --> SetSelectedIde
        SetSelectedIde --> SetSelectedWsClass
    }
    
    state LoadingAutoStart {
        [*] --> CheckRememberedOptions
        CheckRememberedOptions --> ApplyRemembered: if found
        CheckRememberedOptions --> ApplyDefaults: if not found
        ApplyRemembered --> UpdateDirtyState
        ApplyDefaults --> UpdateDirtyState
    }
    
    state AllDone {
        [*] --> ReadyForCreation
        ReadyForCreation --> AutostartIfEnabled
    }
```

Sources:
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:69-148]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:214-236]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:353-425]()
- [components/dashboard/src/hooks/use-dirty-state.ts:1-50]()

## Repository Selection with RepositoryFinder

The `RepositoryFinder` component provides a sophisticated repository search and selection interface that combines multiple data sources and handles organization-specific restrictions.

**RepositoryFinder Data Sources and Architecture**
```mermaid
flowchart TD
    A["RepositoryFinder"] -->|"useUnifiedRepositorySearch"| B["Multiple Data Sources"]
    
    subgraph "Data Sources"
        B1["useSuggestedRepositories"] -->|"recent + user repos"| C["SuggestedRepository[]"]
        B2["useSearchRepositories"] -->|"searchString query"| C
        B3["useListConfigurations"] -->|"imported projects"| C
        B4["PREDEFINED_REPOS"] -->|"demo repositories"| C
        B5["useOrgSuggestedRepos"] -->|"org examples"| C
    end
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    B --> B5
    
    C -->|"deduplicateAndFilterRepositories"| D["Unified Results"]
    
    A -->|"Combobox"| E["Search Input"]
    A -->|"ComboboxSelectedItem"| F["Selected Repository Display"]
    
    D -->|"getElements()"| G["ComboboxElement[]"]
    G -->|"SuggestedRepositoryOption"| H["Repository Options UI"]
    G -->|"PredefinedRepositoryOption"| I["Demo Options UI"]
```

**Repository Selection State Management**
```mermaid
sequenceDiagram
    participant U as User
    participant RF as RepositoryFinder
    participant CWP as CreateWorkspacePage
    participant UC as useConfiguration
    
    U->>RF: Select repository
    RF->>RF: handleSelectionChange(selectedID)
    RF->>CWP: onChange(SuggestedRepository)
    CWP->>CWP: handleContextURLChange(repo)
    CWP->>CWP: setContextURL(repo.url)
    CWP->>CWP: setSelectedProjectID(repo.configurationId)
    CWP->>UC: trigger configuration query
    UC->>CWP: configuration data
    CWP->>RF: Update selected state
```

The component supports different filtering modes based on organization restrictions:

| Prop | Purpose | Usage |
|---|---|---|
| `onlyConfigurations` | Restrict to imported projects only | When user lacks `START_ARBITRARY_REPOS` permission |
| `excludeConfigurations` | Hide project entries | For repository import workflows |
| `showExamples` | Display predefined demo repos | Default workspace creation |

Sources:
- [components/dashboard/src/components/RepositoryFinder.tsx:82-194]()
- [components/dashboard/src/components/RepositoryFinder.tsx:299-438]()
- [components/dashboard/src/data/git-providers/unified-repositories-search-query.ts:29-84]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:214-227]()

## IDE Selection with SelectIDEComponent

The `SelectIDEComponent` provides IDE selection with version control and organization policy enforcement. It uses the `useAllowedWorkspaceEditorsMemo` hook to compute available options based on configuration and organization restrictions.

**IDE Selection Architecture**
```mermaid
flowchart TD
    A["SelectIDEComponent"] -->|"useAllowedWorkspaceEditorsMemo"| B["IDE Options Query"]
    
    subgraph "IDE Data Processing"
        B1["useIDEOptions()"] -->|"installation options"| C["getAllowedWorkspaceEditors()"]
        B2["useOrgSettingsQuery()"] -->|"restrictedEditorNames"| C
        B3["useConfiguration()"] -->|"repo restrictions"| C
        C -->|"AllowedWorkspaceEditor[]"| D["Filtered & Sorted Options"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    
    A -->|"Combobox"| E["IDE Selection Dropdown"]
    A -->|"IdeOptionElementSelected"| F["Selected IDE Display"]
    
    D -->|"getElements()"| G["IdeOptionElementInDropDown"]
    G -->|"ide.logo"| H["IDE Icon"]
    G -->|"ide.title"| I["IDE Name"]
    G -->|"ide.imageVersion"| J["Version Info"]
    
    A -->|"onSelectionChange"| K["parseId(ide-latest)"]
    K -->|"ide, useLatest"| L["CreateWorkspacePage"]
```

**IDE Version and Feature Management**
```mermaid
flowchart TD
    A["IDE Selection"] --> B{Version Type}
    B -->|"Stable"| C["pinnedEditorVersions.get(ide)"]
    B -->|"Latest"| D["ide.latestImageVersion"]
    
    C -->|"pinned version"| E["Use Org Pinned Version"]
    C -->|"no pin"| F["Use ide.imageVersion"]
    D -->|"latest"| G["Use Latest Build"]
    
    A --> H{IDE Type}
    H -->|"JetBrains"| I["isJetbrains(ide.id)"]
    I -->|"true"| J["Hide Type Label"]
    I -->|"false"| K["Show Desktop/Web Type"]
    
    A --> L["useLatest checkbox"]
    L -->|"checked"| M["Show Latest Badge"]
    L -->|"unchecked"| N["Show Stable Version"]
```

Error handling and validation:

| Error Condition | Display | Action |
|---|---|---|
| No available editors | Error with org/repo settings link | Prevent creation |
| Selected IDE not supported | IDE name in error message | Suggest alternatives |
| Loading state | Disabled dropdown | Wait for data |

Sources:
- [components/dashboard/src/components/SelectIDEComponent.tsx:30-155]()
- [components/dashboard/src/data/ide-options/ide-options-query.ts:68-161]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:96-105]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:584-602]()

## Workspace Class Selection with SelectWorkspaceClassComponent

The `SelectWorkspaceClassComponent` handles compute resource selection with organization and project-level restrictions. It provides a dropdown interface for available workspace classes with descriptive information.

**Workspace Class Selection Architecture**
```mermaid
flowchart TD
    A["SelectWorkspaceClassComponent"] -->|"useAllowedWorkspaceClassesMemo"| B["Workspace Class Query"]
    
    subgraph "Workspace Class Data"
        B1["useWorkspaceClasses()"] -->|"installation classes"| C["getAllowedWorkspaceClasses()"]
        B2["useOrgSettingsQuery()"] -->|"allowedWorkspaceClasses"| C
        B3["useConfiguration()"] -->|"restrictedWorkspaceClasses"| C
        C -->|"AllowedWorkspaceClass[]"| D["Filtered Classes"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    
    A -->|"Combobox"| E["Class Selection Dropdown"]
    A -->|"WorkspaceClassDropDownElementSelected"| F["Selected Class Display"]
    
    D -->|"getElements()"| G["WorkspaceClassDropDownElement"]
    G -->|"wsClass.displayName"| H["Class Name"]
    G -->|"wsClass.description"| I["Resource Description"]
    
    A -->|"onSelectionChange"| J["CreateWorkspacePage"]
```

**Class Selection Validation and Defaults**
```mermaid
stateDiagram-v2
    [*] --> LoadingClasses
    LoadingClasses --> ValidatingSelection
    
    state ValidatingSelection {
        [*] --> CheckAvailable
        CheckAvailable --> ClassSupported: if class in allowedClasses
        CheckAvailable --> ClassNotSupported: if class not in allowedClasses
        
        ClassSupported --> [*]
        ClassNotSupported --> ShowError
        ShowError --> [*]
    }
    
    ValidatingSelection --> ComputeDefault
    
    state ComputeDefault {
        [*] --> CheckProjectDefault
        CheckProjectDefault --> CheckUserDefault: if no project default
        CheckUserDefault --> UseSystemDefault: if no user default
        UseSystemDefault --> g1_standard
    }
```

The component provides contextual help for workspace class restrictions:

| Error Source | Message | Action Link |
|---|---|---|
| No available classes | "No allowed workspace classes available" | Organization settings + repo settings |
| Selected class not supported | "The workspace class 'X' is not supported" | Class selection required |
| Gitpod.io users | "Need more classes?" | Link to Gitpod Enterprise docs |

Sources:
- [components/dashboard/src/components/SelectWorkspaceClassComponent.tsx:26-142]()
- [components/dashboard/src/data/workspaces/workspace-classes-query.ts:116-148]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:107-116]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:605-614]()

## User Preference Persistence and Auto-start Options

The workspace creation flow stores user preferences per repository to provide a personalized experience on subsequent visits. This is implemented through `User_WorkspaceAutostartOption` objects stored in the user profile.

**Preference Storage and Retrieval Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant CWP as CreateWorkspacePage
    participant UUM as useUpdateCurrentUserMutation
    participant UC as UserContext
    
    Note over CWP: User selects options and creates workspace
    CWP->>CWP: createWorkspace() success
    CWP->>CWP: storeAutoStartOptions()
    CWP->>UUM: mutateAsync(workspaceAutostartOptions)
    UUM->>UC: Update user profile
    UC->>CWP: Updated user object
    
    Note over CWP: User returns to create another workspace for same repo
    CWP->>CWP: useEffect (workspaceContext.data available)
    CWP->>CWP: Find rememberedOptions by cloneURL + orgId
    CWP->>CWP: Apply remembered IDE and workspace class
    CWP->>CWP: setSelectedIde(remembered, false)
    CWP->>CWP: setSelectedWsClass(remembered, false)
```

**Auto-start Option Data Structure**
```mermaid
classDiagram
    class User_WorkspaceAutostartOption {
        +cloneUrl: string
        +organizationId: string
        +workspaceClass: string
        +editorSettings: EditorReference
    }
    
    class EditorReference {
        +name: string
        +version: "latest" | "stable"
        +preferToolbox: boolean
    }
    
    User_WorkspaceAutostartOption --> EditorReference: contains
    
    class CreateWorkspacePage {
        +storeAutoStartOptions()
        +workspaceAutostartOptions: User_WorkspaceAutostartOption[]
        +rememberedOptions: User_WorkspaceAutostartOption
    }
    
    CreateWorkspacePage --> User_WorkspaceAutostartOption: manages
```

The system maintains up to 40 recent options per user and applies dirty state tracking to avoid overriding manual user changes:

| State Variable | Dirty Tracking | Behavior |
|---|---|---|
| `selectedIde` | `selectedIdeIsDirty` | Don't apply remembered if user manually changed |
| `selectedWsClass` | `selectedWsClassIsDirty` | Don't apply remembered if user manually changed |
| `useLatestIde` | N/A | Always apply from remembered options |
| `preferToolbox` | N/A | Always apply from remembered options |

Sources:
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:145-191]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:367-425]()
- [components/dashboard/src/hooks/use-dirty-state.ts:1-50]()

## Workspace Creation and Submission Process

The workspace creation process handles form validation, API requests, preference storage, and navigation. The flow supports both manual creation and automatic creation through the autostart feature.

**Workspace Creation Flow with Error Handling**
```mermaid
sequenceDiagram
    participant U as User
    participant CWP as CreateWorkspacePage
    participant CWM as useCreateWorkspaceMutation
    participant API as Backend API
    
    U->>CWP: Click "Continue" or Ctrl+Enter
    CWP->>CWP: Validate continueButtonDisabled
    alt Valid Form
        CWP->>CWP: createWorkspace(options)
        CWP->>CWP: Build CreateAndStartWorkspaceRequest
        Note over CWP: Set organizationId, configurationId, contextUrl
        CWP->>CWM: createWorkspace(opts)
        CWM->>API: CreateAndStartWorkspaceRequest
        alt Success
            API->>CWM: workspace with status.workspaceUrl
            CWM->>CWP: result
            CWP->>CWP: storeAutoStartOptions()
            CWP->>CWP: window.location.href = workspaceUrl
        else Error
            API->>CWM: Error response
            CWM->>CWP: error
            CWP->>CWP: Display ErrorMessage component
        end
    else Invalid Form
        Note over CWP: Button remains disabled
    end
```

**CreateAndStartWorkspaceRequest Structure**
```mermaid
classDiagram
    class CreateAndStartWorkspaceRequest {
        +source: ContextURL | LocalDefinition
        +metadata: RequestMetadata
        +forceDefaultConfig: boolean
    }
    
    class ContextURL {
        +url: string
        +workspaceClass: string
        +editor: EditorReference
    }
    
    class RequestMetadata {
        +organizationId: string
        +configurationId: string
    }
    
    class EditorReference {
        +name: string
        +version: "latest" | undefined
        +preferToolbox: boolean
    }
    
    CreateAndStartWorkspaceRequest --> ContextURL: source.value
    CreateAndStartWorkspaceRequest --> RequestMetadata: metadata
    ContextURL --> EditorReference: editor
```

**Button State and Validation Logic**
```mermaid
flowchart TD
    A["continueButtonDisabled"] --> B{Check Conditions}
    
    B -->|"autostart = true"| C["Disabled"]
    B -->|"workspaceContext.isLoading"| C
    B -->|"!contextURL"| C
    B -->|"errorIde exists"| C
    B -->|"errorWsClass exists"| C
    B -->|"workspaceContext.error (except INVALID_GITPOD_YML)"| C
    
    B -->|"All valid"| D["Enabled"]
    
    C --> E["LoadingButton disabled"]
    D --> F["LoadingButton enabled"]
    
    E --> G["User cannot submit"]
    F --> H["User can submit with createWorkspace()"]
```

The autostart feature bypasses user interaction when `refererIDE` is detected or when the `autostart` state is true, automatically triggering workspace creation once all options are loaded.

Sources:
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:251-343]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:346-351]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:430-446]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:449-489]()

## Error Handling and User Feedback

The workspace creation UI provides comprehensive error handling with actionable recovery options. Errors are displayed through the `ErrorMessage` component with specific UI treatments for each error type.

**Error Handling Component Architecture**
```mermaid
flowchart TD
    A["CreateWorkspacePage"] --> B{Error Source}
    
    B -->|"createWorkspaceMutation.error"| C["Workspace Creation Error"]
    B -->|"workspaceContext.error"| D["Repository Context Error"]
    B -->|"needsGitAuthorization"| E["Git Authorization Required"]
    
    C --> F["ErrorMessage Component"]
    D --> F
    E --> G["AuthorizeGit Component"]
    
    F --> H{Error Code}
    H -->|"NOT_AUTHENTICATED"| I["tryAuthorize() with scopes"]
    H -->|"NOT_FOUND"| J["RepositoryNotFound Component"]
    H -->|"PERMISSION_DENIED"| K["Access Denied Message"]
    H -->|"TOO_MANY_RUNNING_WORKSPACES"| L["LimitReachedParallelWorkspacesModal"]
    H -->|"PAYMENT_SPENDING_LIMIT_REACHED"| M["UsageLimitReachedModal"]
    H -->|"INVALID_GITPOD_YML"| N["Warning + Allow Continue"]
    H -->|"USER_BLOCKED"| O["Redirect to /blocked"]
```

**Repository Not Found Error Details**
```mermaid
flowchart TD
    A["RepositoryNotFound"] --> B{Check User Permissions}
    
    B -->|"!userScopes.includes(missingScope)"| C["Request Additional Permissions"]
    B -->|"userIsOwner"| D["Repository Not Found Message"]
    B -->|"!updatedRecently"| E["Organization Access Request"]
    B -->|"GitHub OAuth Restrictions"| F["Organization Permissions Link"]
    
    C --> G["Grant Access Button -> authorizeURL"]
    D --> H["Simple Error Message"]
    E --> I["Request Access Button -> authorizeURL"]
    F --> J["Check Organization Permissions Link"]
    
    subgraph "Authorization URL Generation"
        K["gitpodHostUrl.withApi()"] --> L["/authorize?returnTo=...&host=...&scopes=..."]
    end
    
    G --> K
    I --> K
```

**Component Error States and Recovery Actions**

| Component | Error Condition | UI Treatment | Recovery Action |
|---|---|---|---|
| `RepositoryFinder` | Git authorization needed | `AuthorizeGit` overlay | OAuth flow |
| `SelectIDEComponent` | No available editors | Error text + settings links | Admin configuration |
| `SelectWorkspaceClassComponent` | No available classes | Error text + settings links | Admin configuration |
| `CreateWorkspacePage` | Workspace creation failure | `ErrorMessage` + specific actions | Context-dependent |

The error system provides contextual help with direct links to resolve issues:

- Organization settings for policy restrictions
- Repository settings for project-specific configurations  
- OAuth authorization flows for Git provider access
- Billing management for usage limit issues

Sources:
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:502-517]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:540-562]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:683-850]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:852-862]()

## StartWorkspace Process

After creation, the workspace goes through a starting process handled by the `StartWorkspace` component. This component:

1. Shows the workspace startup phases (preparing, creating, starting, running)
2. Displays appropriate messages for each phase
3. Handles errors during the startup process
4. Redirects the user to the workspace when it's ready

```mermaid
stateDiagram-v2
    [*] --> Preparing
    Preparing --> Creating
    Creating --> Starting
    Starting --> Running
    Running --> [*]
    
    state Preparing {
        CheckingResources
        AllocatingResources
    }
    
    state Creating {
        PullingImage
    }
    
    state Starting {
        InitializingContent
        LoadingPrebuild
    }
    
    state Running {
        OpeningIDE
    }
    
    Preparing --> ImageBuild: If image needs building
    ImageBuild --> Starting: Image ready
    
    state ImageBuild {
        BuildingImage
    }
    
    Preparing --> Error: Failure
    Creating --> Error: Failure
    Starting --> Error: Failure
    ImageBuild --> Error: Failure
```

Sources:
- [components/dashboard/src/start/StartWorkspace.tsx:507-532]()
- [components/dashboard/src/start/StartPage.tsx:29-52]()

### Workspace Phases

The workspace initialization goes through several phases:

1. **Preparing**: Allocating resources and preparing to create the workspace
2. **ImageBuild** (conditional): Building the Docker image if necessary 
3. **Creating**: Creating the workspace container
4. **Initializing**: Setting up the workspace content (git clone, prebuild)
5. **Running**: Workspace is running and IDE is being initialized

Each phase has corresponding UI feedback to keep the user informed of progress.

Sources:
- [components/dashboard/src/start/StartWorkspace.tsx:507-562]()
- [components/dashboard/src/start/StartPage.tsx:55-77]()

### Prebuild Loading

If a workspace is using a prebuild, the system will:

1. Check for available prebuilds for the repository and branch
2. Display prebuild logs if a prebuild is being loaded
3. Show appropriate messaging if using a prebuild or if a prebuild is unavailable

```mermaid
flowchart TD
    A["Workspace Starting"] --> B{Has Prebuild?}
    B -->|"Yes"| C["Load Prebuild"]
    B -->|"No"| D["Normal Initialization"]
    
    C --> E["Show Prebuild Logs"]
    C --> F["Initialize from Prebuild"]
    F --> G["Running Workspace"]
    
    D --> H["Regular Git Clone"]
    H --> G
```

Sources:
- [components/dashboard/src/start/StartWorkspace.tsx:553-562]()
- [components/dashboard/src/components/PrebuildLogs.tsx:31-50]()

### Authentication During Start

During the workspace start process, authentication is verified to ensure:

1. The user has appropriate permissions to access the workspace
2. Authentication cookies are set for workspace access
3. Proper redirection occurs after authentication verification

Sources:
- [components/dashboard/src/start/StartWorkspace.tsx:359-383]()
- [components/dashboard/src/start/StartWorkspace.tsx:413-467]()

## Organization Billing Considerations

The organization context affects billing for workspace creation and usage:

1. Organizations may have usage limits that restrict workspace creation
2. The `UsageLimitReachedModal` is shown when an organization has reached its spending limit
3. Organizations on free plans have different resource constraints than paid organizations
4. Organization owners can manage billing settings to adjust usage limits

```mermaid
flowchart TD
    A["Create Workspace"] --> B{Check Usage Limits}
    B -->|"Within Limits"| C["Proceed with Creation"]
    B -->|"Limit Reached"| D["Show UsageLimitReachedModal"]
    
    D --> E["Organization Owner Actions"]
    E --> E1["Increase Usage Limit"]
    E --> E2["Change Billing Settings"]
    
    E1 --> F["Resume Creation"]
    E2 --> F
```

Sources:
- [components/dashboard/src/components/UsageBasedBillingConfig.tsx:27]()
- [components/dashboard/src/components/UsageLimitReachedModal.tsx:13-44]()
- [components/dashboard/src/teams/TeamUsageBasedBilling.tsx:13-35]()

## Code Flow Summary

The complete flow for workspace creation involves multiple components interacting:

1. User navigates to the CreateWorkspacePage
2. User selects repository and configures options
3. CreateWorkspace method sends request to backend
4. StartWorkspace component handles initialization phases
5. User is redirected to running workspace

This process involves coordination between frontend components, backend services, and workspace infrastructure to deliver a seamless experience for creating development environments.

Sources:
- [components/dashboard/src/app/AppRoutes.tsx:97-121]()
- [components/dashboard/src/workspaces/CreateWorkspacePage.tsx:66-648]()
- [components/dashboard/src/start/StartWorkspace.tsx:115-467]()

---

# Page: Package Management and Dependencies

# Package Management and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/content-service-api/typescript/package.json](components/content-service-api/typescript/package.json)
- [components/dashboard/package.json](components/dashboard/package.json)
- [components/dashboard/src/data/setup.tsx](components/dashboard/src/data/setup.tsx)
- [components/dashboard/src/index.tsx](components/dashboard/src/index.tsx)
- [components/gitpod-db/package.json](components/gitpod-db/package.json)
- [components/gitpod-protocol/package.json](components/gitpod-protocol/package.json)
- [components/ide-metrics-api/typescript-grpc/package.json](components/ide-metrics-api/typescript-grpc/package.json)
- [components/image-builder-api/typescript/package.json](components/image-builder-api/typescript/package.json)
- [components/server/package.json](components/server/package.json)
- [components/supervisor-api/typescript-grpc/package.json](components/supervisor-api/typescript-grpc/package.json)
- [components/ws-daemon-api/typescript/package.json](components/ws-daemon-api/typescript/package.json)
- [components/ws-manager-api/typescript/package.json](components/ws-manager-api/typescript/package.json)
- [components/ws-manager-bridge-api/typescript/package.json](components/ws-manager-bridge-api/typescript/package.json)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



This document covers the frontend package structure, dependency management, and data management systems used in Gitpod's frontend components. It focuses on the React-based dashboard application, TypeScript configuration, and React Query implementation for efficient data fetching and caching.

## Overview

Gitpod's frontend architecture uses a monorepo structure with Yarn workspaces to manage multiple packages. The main dashboard application leverages modern React patterns, TypeScript for type safety, and React Query for sophisticated data management with persistence capabilities.

### Package Structure Overview

```mermaid
flowchart TB
    subgraph "Root Workspace"
        RootPackage["package.json<br/>Yarn Workspaces"]
        YarnLock["yarn.lock<br/>Dependency Lock File"]
    end
    
    subgraph "Frontend Packages"
        Dashboard["@gitpod/dashboard<br/>React Application"]
        Protocol["@gitpod/gitpod-protocol<br/>Shared Types & Interfaces"]
        PublicAPI["@gitpod/public-api<br/>API Client Library"]
    end
    
    subgraph "Backend API Packages"
        Server["@gitpod/server<br/>Node.js Backend"]
        WSManager["@gitpod/ws-manager<br/>Workspace Management"]
        ContentService["@gitpod/content-service<br/>Content Management"]
    end
    
    RootPackage --> Dashboard
    RootPackage --> Protocol
    RootPackage --> PublicAPI
    RootPackage --> Server
    RootPackage --> WSManager
    RootPackage --> ContentService
    
    Dashboard --> Protocol
    Dashboard --> PublicAPI
    Server --> Protocol
```

The package management system uses Yarn workspaces to coordinate dependencies across multiple related packages, enabling efficient development and consistent versioning.

Sources:
- [package.json:20-27]()
- [components/dashboard/package.json:1-5]()
- [components/gitpod-protocol/package.json:1-5]()

## Dashboard Package Dependencies

The dashboard application uses a comprehensive set of modern React libraries and tools for building the user interface and managing application state.

### Core Dependencies Structure

```mermaid
graph TB
    subgraph "React Ecosystem"
        React["react@17.0.1<br/>Core React Library"]
        ReactDOM["react-dom@17.0.1<br/>DOM Rendering"]
        ReactRouter["react-router-dom@5.2.0<br/>Client-side Routing"]
    end
    
    subgraph "Data Management"
        ReactQuery["@tanstack/react-query@4.29.19<br/>Server State Management"]
        QueryPersist["@tanstack/react-query-persist-client@4.29.19<br/>Offline Persistence"]
        QueryDevtools["@tanstack/react-query-devtools@4.29.19<br/>Development Tools"]
    end
    
    subgraph "UI Components"
        RadixUI["@radix-ui/* components<br/>Accessible UI Primitives"]
        Lucide["lucide-react@0.474.0<br/>Icon Library"]
        TailwindCSS["tailwindcss@3.4.4<br/>Utility-first CSS"]
    end
    
    subgraph "API Communication"
        ConnectRPC["@connectrpc/connect-web@1.1.2<br/>RPC Client"]
        Protobuf["@bufbuild/protobuf@1.3.3<br/>Protocol Buffers"]
        GitpodProtocol["@gitpod/gitpod-protocol@0.1.5<br/>Shared Types"]
    end
    
    React --> ReactDOM
    React --> ReactRouter
    ReactQuery --> QueryPersist
    ReactQuery --> QueryDevtools
    RadixUI --> TailwindCSS
```

The dashboard leverages React Query as the primary data fetching and caching solution, with specialized persistence capabilities for offline functionality.

Sources:
- [components/dashboard/package.json:6-69]()
- [components/dashboard/src/index.tsx:15-28]()

## React Query Data Management

The dashboard implements a sophisticated data management system using React Query with custom persistence and protobuf message handling.

### Query Client Setup

```mermaid
flowchart TB
    subgraph "setupQueryClientProvider()"
        QueryClient["QueryClient<br/>Central Query Manager"]
        QueryCache["QueryCache<br/>Error Handling"]
        Persister["IDBPersister<br/>IndexedDB Storage"]
    end
    
    subgraph "Persistence Layer"
        IDBKeyVal["idb-keyval<br/>IndexedDB Abstraction"]
        Dehydrate["dehydrate()<br/>Protobuf Serialization"]
        Hydrate["hydrate()<br/>Protobuf Deserialization"]
    end
    
    subgraph "React Provider Tree"
        PersistProvider["PersistQueryClientProvider"]
        GitpodProvider["GitpodQueryClientProvider"]
        DevTools["ReactQueryDevtools"]
    end
    
    QueryClient --> QueryCache
    QueryClient --> Persister
    Persister --> IDBKeyVal
    Persister --> Dehydrate
    Persister --> Hydrate
    
    PersistProvider --> GitpodProvider
    GitpodProvider --> DevTools
```

The `setupQueryClientProvider` function in [components/dashboard/src/data/setup.tsx:48-100]() creates a configured React Query client with IndexedDB persistence and protobuf message serialization support.

### Protobuf Message Persistence

```mermaid
flowchart LR
    subgraph "Supported Message Types"
        OrgClasses["OrganizationClasses<br/>@gitpod/public-api"]
        WorkspaceClasses["WorkspaceClasses<br/>@gitpod/public-api"]
        UserClasses["UserClasses<br/>@gitpod/public-api"]
        ConfigClasses["ConfigurationClasses<br/>@gitpod/public-api"]
    end
    
    subgraph "Serialization Process"
        Message["Message Instance"]
        TypeName["Extract typeName"]
        JSON["toJsonString()"]
        Serialized["'|typeName|jsonString'"]
    end
    
    Message --> TypeName
    TypeName --> JSON
    JSON --> Serialized
    
    OrgClasses -.-> Message
    WorkspaceClasses -.-> Message
    UserClasses -.-> Message
    ConfigClasses -.-> Message
```

Sources:
- [components/dashboard/src/data/setup.tsx:160-184]()
- [components/dashboard/src/data/setup.tsx:185-235]()

## TypeScript Configuration

The frontend packages use TypeScript for type safety and improved developer experience across the entire application.

### TypeScript Package Dependencies

| Package | TypeScript Version | Purpose |
|---------|-------------------|---------|
| @gitpod/dashboard | ^5.5.4 | Main dashboard application types |
| @gitpod/gitpod-protocol | ^5.5.4 | Shared protocol types and interfaces |
| @gitpod/server | ^5.7.3 | Backend server type definitions |
| Root workspace | ~4.4.4 | Base TypeScript configuration |

### Type Safety Architecture

```mermaid
flowchart TB
    subgraph "Type Definitions"
        ProtocolTypes["@gitpod/gitpod-protocol<br/>Shared Types & Interfaces"]
        PublicAPITypes["@gitpod/public-api<br/>Generated Protobuf Types"]
        DashboardTypes["Dashboard Component Types<br/>React Props & State"]
    end
    
    subgraph "Type Usage"
        ReactComponents["React Components<br/>.tsx files"]
        DataLayer["Data Layer<br/>React Query hooks"]
        ServiceLayer["Service Layer<br/>API client interfaces"]
    end
    
    ProtocolTypes --> ReactComponents
    ProtocolTypes --> DataLayer
    PublicAPITypes --> ServiceLayer
    DashboardTypes --> ReactComponents
    
    ReactComponents --> DataLayer
    DataLayer --> ServiceLayer
```

The type system ensures consistency between frontend components and backend APIs, with shared type definitions in the `@gitpod/gitpod-protocol` package.

Sources:
- [components/dashboard/package.json:103]()
- [components/gitpod-protocol/package.json:35]()
- [components/server/package.json:155]()

## Build Tools and Development

The frontend packages use modern build tools and development workflows optimized for React development.

### Dashboard Build Configuration

```mermaid
flowchart TB
    subgraph "Build Tools"
        Craco["@craco/craco@7.1.0<br/>Create React App Config Override"]
        ReactScripts["react-scripts@5.0.1<br/>Build Scripts & Webpack"]
        TailwindCSS["tailwindcss@3.4.4<br/>CSS Framework"]
        PostCSS["postcss@8.4.38<br/>CSS Processing"]
    end
    
    subgraph "Development Tools"
        ESLint["eslint@8.47.0<br/>Code Linting"]
        TypeScript["typescript@5.5.4<br/>Type Checking"]
        TestingLibrary["@testing-library/*<br/>Testing Framework"]
    end
    
    subgraph "Build Process"
        Source["src/ directory"]
        Build["build/ directory"]
        Assets["Static Assets"]
    end
    
    Craco --> ReactScripts
    ReactScripts --> TailwindCSS
    TailwindCSS --> PostCSS
    
    Source --> ESLint
    Source --> TypeScript
    Source --> Build
    Build --> Assets
```

### Package Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `start` | `craco start` | Development server with HMR |
| `build` | `craco build --verbose` | Production build |
| `lint` | `eslint --max-warnings=0` | Code quality checking |
| `test` | `craco test` | Unit test execution |

Sources:
- [components/dashboard/package.json:106-116]()
- [components/dashboard/package.json:96-104]()

## Dependency Version Management

The project uses Yarn's lock file mechanism to ensure consistent dependency versions across all environments and developers.

### Version Locking Strategy

```mermaid
flowchart TB
    subgraph "Version Control"
        YarnLock["yarn.lock<br/>87,000+ lines<br/>Locked Dependency Tree"]
        PackageJSON["package.json files<br/>Version Ranges"]
        Resolutions["Package Resolutions<br/>Override Conflicts"]
    end
    
    subgraph "Key Dependencies"
        React["react@17.0.1<br/>Fixed Version"]
        TypeScript["typescript@~4.4.4<br/>Range Version"]
        ESLint["eslint@^8.47.0<br/>Compatible Version"]
        TailwindCSS["tailwindcss@^3.4.4<br/>Compatible Version"]
    end
    
    PackageJSON --> YarnLock
    Resolutions --> YarnLock
    
    YarnLock --> React
    YarnLock --> TypeScript
    YarnLock --> ESLint
    YarnLock --> TailwindCSS
```

### Workspace Dependencies

The root package defines workspace structure and shared development dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| @types/node | ^18.18.8 | Node.js type definitions |
| typescript | ~4.4.4 | TypeScript compiler |
| ts-node | ^10.4.0 | TypeScript execution environment |
| rimraf | ^3.0.2 | Cross-platform file removal |

Sources:
- [yarn.lock:1-10]()
- [package.json:6-12]()
- [package.json:28-30]()

## Application Initialization

The dashboard application follows a structured initialization process that sets up all necessary providers and context.

### Bootstrap Sequence

```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant BootApp as "bootApp()"
    participant Setup as "setupQueryClientProvider()"
    participant ReactDOM as "ReactDOM.render()"
    participant Providers as "Context Providers"
    
    Browser->>BootApp: Load application
    BootApp->>BootApp: URL normalization & redirects
    BootApp->>Setup: Create query client
    Setup->>BootApp: GitpodQueryClientProvider
    BootApp->>ReactDOM: Render component tree
    ReactDOM->>Providers: Initialize contexts
    Providers->>Browser: Application ready
```

### Provider Hierarchy

```mermaid
flowchart TB
    subgraph "React Provider Tree"
        StrictMode["React.StrictMode"]
        ThemeProvider["ThemeContextProvider"]
        ErrorBoundary["ReloadPageErrorBoundary"]
        Router["BrowserRouter"]
        QueryProvider["GitpodQueryClientProvider"]
        QueryErrorBoundary["QueryErrorBoundary"]
        ConfettiProvider["ConfettiContextProvider"]
        ToastProvider["ToastContextProvider"]
        UserProvider["UserContextProvider"]
        PaymentProvider["PaymentContextProvider"]
        AppRouter["RootAppRouter"]
    end
    
    StrictMode --> ThemeProvider
    ThemeProvider --> ErrorBoundary
    ErrorBoundary --> Router
    Router --> QueryProvider
    QueryProvider --> QueryErrorBoundary
    QueryErrorBoundary --> ConfettiProvider
    ConfettiProvider --> ToastProvider
    ToastProvider --> UserProvider
    UserProvider --> PaymentProvider
    PaymentProvider --> AppRouter
```

This initialization pattern ensures proper error boundaries, data management setup, and context availability throughout the application.

Sources:
- [components/dashboard/src/index.tsx:30-86]()
- [components/dashboard/src/data/setup.tsx:89-99]()

## API Interfaces and Contracts

The communication between client and server is governed by two primary interfaces:

### GitpodServer Interface

Defines all methods that can be called by clients:

```mermaid
classDiagram
    class GitpodServer {
        +getLoggedInUser()
        +getWorkspaces(options)
        +createWorkspace(options)
        +startWorkspace(id, options)
        +stopWorkspace(id)
        +deleteWorkspace(id)
        +getAuthProviders()
        +getToken(query)
        +getTeams()
        +createTeam(name)
        +setEnvVar(variable)
        ...
    }
```

### GitpodClient Interface

Defines callback methods that the server can invoke on connected clients:

```mermaid
classDiagram
    class GitpodClient {
        +onInstanceUpdate(instance)
        +onWorkspaceImageBuildLogs(info, content)
        +onPrebuildUpdate(update)
        +notifyDidOpenConnection()
        +notifyDidCloseConnection()
    }
```

Sources:
- [components/gitpod-protocol/src/gitpod-service.ts:63-286]()
- [components/gitpod-protocol/src/gitpod-service.ts:507-584]()

## Conclusion

The API communication system in Gitpod provides a robust and efficient mechanism for client-server interaction. By using WebSockets for most communications, it enables real-time updates and bidirectional communication while maintaining strong security through proper authentication, authorization, and rate limiting.

Understanding this architecture is crucial for developing new features, debugging issues, and ensuring the overall system performance and reliability.

Sources:
- [components/gitpod-protocol/src/gitpod-service.ts:1-600]()
- [components/server/src/workspace/gitpod-server-impl.ts:1-200]()
- [components/dashboard/src/App.tsx:1-100]()
- [components/server/src/auth/rate-limiter.ts:1-100]()

---

# Page: DevOps and Infrastructure

# DevOps and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/delete-preview/Dockerfile](.github/actions/delete-preview/Dockerfile)
- [.github/actions/deploy-gitpod/Dockerfile](.github/actions/deploy-gitpod/Dockerfile)
- [.github/actions/deploy-monitoring-satellite/Dockerfile](.github/actions/deploy-monitoring-satellite/Dockerfile)
- [.github/actions/preview-create/Dockerfile](.github/actions/preview-create/Dockerfile)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/code-nightly.yml](.github/workflows/code-nightly.yml)
- [.github/workflows/ide-integration-tests.yml](.github/workflows/ide-integration-tests.yml)
- [.github/workflows/jetbrains-auto-update-template.yml](.github/workflows/jetbrains-auto-update-template.yml)
- [.github/workflows/jetbrains-integration-test.yml](.github/workflows/jetbrains-integration-test.yml)
- [.github/workflows/preview-env-check-regressions.yml](.github/workflows/preview-env-check-regressions.yml)
- [.github/workflows/preview-env-gc.yml](.github/workflows/preview-env-gc.yml)
- [.github/workflows/workspace-integration-tests.yml](.github/workflows/workspace-integration-tests.yml)
- [.werft/jobs/build/public-api/personal-access-token-signing-key.yaml](.werft/jobs/build/public-api/personal-access-token-signing-key.yaml)
- [dev/preview/workflow/preview/deploy-gitpod.sh](dev/preview/workflow/preview/deploy-gitpod.sh)

</details>



This document covers the build, deployment, and infrastructure management systems that power the Gitpod platform. This includes CI/CD pipelines, preview environment provisioning, container image building, and development tooling automation.

For information about workspace orchestration and runtime components, see [Workspace Management](#3). For details about the installer and deployment configuration, see [Installer System](#5.3).

## CI/CD Pipeline Overview

The Gitpod project uses GitHub Actions as its primary CI/CD system, orchestrated through a comprehensive build pipeline that handles testing, building, security scanning, and deployment.

### Main Build Workflow

The core build process is defined in `.github/workflows/build.yml` and consists of several coordinated jobs:

```mermaid
graph TB
    subgraph "Build Pipeline Jobs"
        CreateRunner["create-runner<br/>GCE VM Provisioning"]
        Config["configuration<br/>Job Parameters"]
        BuildPreview["build-previewctl<br/>Preview Tool Build"]
        Infrastructure["infrastructure<br/>Preview Environment"]
        BuildGitpod["build-gitpod<br/>Main Build & Test"]
        Install["install<br/>Gitpod Deployment"]
        IntegrationTest["integration-test<br/>End-to-End Testing"]
        InstallApp["install-app<br/>Production Deploy"]
    end
    
    subgraph "Parallel Workflows"
        WorkspaceTests["workspace-integration-tests-main"]
        IDECode["ide-code-updates"]
        IDEJB["ide-jb-updates"]
    end
    
    CreateRunner --> Config
    Config --> BuildPreview
    Config --> BuildGitpod
    BuildPreview --> Infrastructure
    BuildGitpod --> Install
    Infrastructure --> Install
    Install --> IntegrationTest
    BuildGitpod --> InstallApp
    BuildGitpod --> WorkspaceTests
    BuildGitpod --> IDECode
    BuildGitpod --> IDEJB
```

**Sources:** [.github/workflows/build.yml:31-621]()

### Build Configuration and Feature Flags

The build system supports extensive configuration through PR body checkboxes and environment variables:

| Configuration | Purpose | Code Reference |
|---------------|---------|----------------|
| `preview_enable` | Enable preview environment creation | [.github/workflows/build.yml:52]() |
| `with_integration_tests` | Run specific integration test suites | [.github/workflows/build.yml:65]() |
| `build_no_cache` | Force rebuild without Leeway cache | [.github/workflows/build.yml:54]() |
| `with_large_vm` | Use larger VM for builds | [.github/workflows/build.yml:56]() |
| `publish_to_npm` | Publish packages to NPM registry | [.github/workflows/build.yml:57]() |

**Sources:** [.github/workflows/build.yml:52-68]()

### Leeway Build System Integration

The pipeline integrates with Leeway, Gitpod's custom build system, for efficient caching and dependency management:

```mermaid
graph LR
    subgraph "Leeway Build Process"
        LeewayVet["leeway vet<br/>Validation"]
        DevBuild["leeway build dev:all<br/>Development Images"] 
        MainBuild["leeway build<br/>Production Components"]
        VulnScan["leeway sbom scan<br/>Security Scanning"]
    end
    
    subgraph "Caching Strategy"
        RemoteCache["Remote Cache Buckets<br/>leeway-cache-main-c514a01<br/>leeway-cache-dev-3ac8ef5"]
        ImageRepo["Container Registry<br/>eu.gcr.io/gitpod-core-dev<br/>eu.gcr.io/gitpod-dev-artifact"]
    end
    
    LeewayVet --> DevBuild
    DevBuild --> MainBuild
    MainBuild --> VulnScan
    MainBuild --> ImageRepo
    RemoteCache --> DevBuild
    RemoteCache --> MainBuild
```

**Sources:** [.github/workflows/build.yml:205-316](), [.github/workflows/build.yml:255-316]()

## Preview Environment System

Preview environments provide isolated, ephemeral instances of Gitpod for testing and development. The system automatically provisions infrastructure, deploys Gitpod, and runs integration tests.

### Preview Environment Lifecycle

```mermaid
sequenceDiagram
    participant PR as "Pull Request"
    participant GHA as "GitHub Actions"
    participant Previewctl as "previewctl"
    participant GCP as "Google Cloud"
    participant K8s as "Kubernetes Cluster"
    participant Gitpod as "Gitpod Instance"
    
    PR->>GHA: "Trigger with [x] /werft with-preview"
    GHA->>Previewctl: "leeway build dev/preview/previewctl:cli"
    GHA->>GCP: "Create VM infrastructure"
    GCP->>K8s: "Provision K3s cluster"
    GHA->>Gitpod: "Deploy using installer"
    Gitpod->>GHA: "Health check and integration tests"
    GHA->>PR: "Comment with preview URL"
```

**Sources:** [.github/workflows/build.yml:109-166](), [dev/preview/workflow/preview/deploy-gitpod.sh:1-581]()

### Preview Infrastructure Provisioning

The preview system creates isolated GCE VMs with K3s clusters:

```mermaid
graph TB
    subgraph "Preview Infrastructure Components"
        PreviewName["PREVIEW_NAME<br/>Branch-based naming"]
        GCEInstance["GCE VM Instance<br/>K3s Kubernetes"]
        Certificate["TLS Certificate<br/>certificate-{PREVIEW_NAME}"]
        Domain["preview.gitpod-dev.com<br/>DNS Resolution"]
    end
    
    subgraph "Configuration Management"
        InstallerConfig["installer config<br/>INSTALLER_CONFIG_PATH"]
        WorkspaceClasses["Workspace Classes<br/>g1-standard, g1-small, g1-large"]
        AuthProviders["Auth Provider Secrets<br/>GitHub, GitLab, etc."]
        Analytics["Analytics Configuration<br/>Segment integration"]
    end
    
    PreviewName --> GCEInstance
    Certificate --> Domain
    InstallerConfig --> WorkspaceClasses
    InstallerConfig --> AuthProviders
    InstallerConfig --> Analytics
```

**Sources:** [dev/preview/workflow/preview/deploy-gitpod.sh:14-27](), [dev/preview/workflow/preview/deploy-gitpod.sh:195-217]()

### Deployment Configuration Generation

The deployment script generates comprehensive Gitpod configuration:

**Domain Configuration:**
```bash
DOMAIN="${PREVIEW_NAME}.preview.gitpod-dev.com"
yq w -i "${INSTALLER_CONFIG_PATH}" domain "${DOMAIN}"
```

**Workspace Classes:**
- `g1-standard`: 10GB disk, default class
- `g1-small`: 5GB disk, cost-optimized  
- `g1-large`: 50GB disk, high-performance

**Sources:** [dev/preview/workflow/preview/deploy-gitpod.sh:181-235]()

## Container Registry and Image Management

The system manages container images across multiple registries with environment-specific targeting:

### Registry Strategy

```mermaid
graph TB
    subgraph "Image Repositories"
        CoreDev["eu.gcr.io/gitpod-core-dev<br/>Main Branch Images"]
        DevArtifact["eu.gcr.io/gitpod-dev-artifact<br/>PR/Development Images"]
        GHCR["ghcr.io<br/>GitHub Container Registry"]
    end
    
    subgraph "Image Types"
        DevEnv["dev-environment:main-gha.33389<br/>Build Container"]
        Components["Component Images<br/>server, ws-manager, etc."]
        Versions["versions:VERSION<br/>Version Metadata"]
    end
    
    subgraph "Build Process"
        MainBranch["Main Branch"] --> CoreDev
        PRBranch["PR Branch"] --> DevArtifact
        Components --> CoreDev
        Components --> DevArtifact
        DevEnv --> GHCR
    end
```

**Sources:** [.github/workflows/build.yml:105-107](), [.github/workflows/build.yml:224](), [.github/workflows/build.yml:270]()

### Version Management

The system tracks component versions through a centralized `versions.yaml` file:

**Version Resolution:**
1. Check for existing `/tmp/versions.yaml`
2. Pull from container image: `eu.gcr.io/gitpod-dev-artifact/build/versions:$VERSION`
3. Build from source using Leeway: `components:all-docker`

**Sources:** [dev/preview/workflow/preview/deploy-gitpod.sh:47-59]()

## Security and Vulnerability Management

The CI/CD pipeline includes comprehensive security scanning and vulnerability management:

### SBOM Generation and Scanning

```mermaid
graph LR
    subgraph "Security Pipeline"
        SBOMExport["leeway sbom export<br/>Software Bill of Materials"]
        VulnScan["leeway sbom scan<br/>Vulnerability Detection"]
        CriticalCheck["Critical Vulnerability Check<br/>vulnerability-stats.json"]
        SlackAlert["Slack Notification<br/>Security Alerts"]
    end
    
    subgraph "Scheduled Security"
        DailyScan["Daily Cron: 0 0 * * *<br/>Vulnerability Monitoring"]
        FailureNotify["notify-scheduled-failure<br/>Alert on Critical Issues"]
    end
    
    SBOMExport --> VulnScan
    VulnScan --> CriticalCheck
    CriticalCheck --> SlackAlert
    DailyScan --> SBOMExport
    CriticalCheck --> FailureNotify
```

**Sources:** [.github/workflows/build.yml:24-29](), [.github/workflows/build.yml:342-390](), [.github/workflows/build.yml:591-601]()

### Security Artifact Management

The pipeline generates and uploads security artifacts:

- **SBOMs**: Software Bill of Materials for all components
- **Vulnerability Reports**: Detailed security scan results
- **Critical Alert System**: Automated notifications for high-severity issues

**Sources:** [.github/workflows/build.yml:391-400]()

## Integration Testing Framework

The system includes multiple specialized integration testing workflows:

### Test Suite Organization

```mermaid
graph TB
    subgraph "Integration Test Types"
        WorkspaceTests["workspace-integration-tests.yml<br/>Core Workspace Functionality"]
        IDETests["ide-integration-tests.yml<br/>IDE Feature Testing"]
        SmokeTests["preview-env-check-regressions.yml<br/>Basic Functionality"]
        JetBrainsTests["jetbrains-integration-test.yml<br/>JB IDE Validation"]
    end
    
    subgraph "Test Infrastructure"
        TestEnv["Test Environment<br/>preview.gitpod-dev.com"]
        TestData["Integration Test Secrets<br/>WORKSPACE_INTEGRATION_TEST_*"]
        TestRunner["GCE Runner VMs<br/>Dedicated Test Execution"]
    end
    
    WorkspaceTests --> TestEnv
    IDETests --> TestEnv
    SmokeTests --> TestEnv
    JetBrainsTests --> TestData
    TestEnv --> TestRunner
```

**Sources:** [.github/workflows/workspace-integration-tests.yml:1-218](), [.github/workflows/ide-integration-tests.yml:1-249](), [.github/workflows/preview-env-check-regressions.yml:1-205]()

### Test Execution Environment

Integration tests run in containerized environments with specific tooling:

**Container Image:** `eu.gcr.io/gitpod-core-dev/dev/dev-environment:main-gha.33389`

**Test Tools:**
- `go-junit-report`: Test result formatting
- `previewctl`: Preview environment management
- `kubectl`: Kubernetes cluster interaction

**Sources:** [.github/workflows/ide-integration-tests.yml:134](), [.github/workflows/workspace-integration-tests.yml:169]()

## Development Environment Automation

The project includes several automated workflows for maintaining development dependencies:

### IDE Update Automation

```mermaid
graph TB
    subgraph "IDE Update Workflows"
        CodeNightly["code-nightly.yml<br/>VS Code Updates"]
        CodeUpdates["code-updates.yml<br/>Stable Release Updates"]
        JBUpdates["jetbrains-updates.yml<br/>JetBrains IDE Updates"]
        JBTemplate["jetbrains-auto-update-template.yml<br/>Reusable JB Workflow"]
    end
    
    subgraph "Update Process"
        NightlyCheck["Check for New Versions<br/>GitHub API Integration"]
        BuildUpdate["leeway build<br/>Updated IDE Images"]
        PublishImage["Container Registry<br/>Updated Images"]
        SlackNotify["Slack Notifications<br/>Update Status"]
    end
    
    CodeNightly --> NightlyCheck
    JBUpdates --> NightlyCheck
    NightlyCheck --> BuildUpdate
    BuildUpdate --> PublishImage
    BuildUpdate --> SlackNotify
```

**Sources:** [.github/workflows/code-nightly.yml:1-71](), [.github/workflows/jetbrains-auto-update-template.yml:1-93]()

This infrastructure provides a comprehensive DevOps foundation that enables rapid development, testing, and deployment of the Gitpod platform while maintaining security and reliability standards.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/delete-preview/Dockerfile](.github/actions/delete-preview/Dockerfile)
- [.github/actions/deploy-gitpod/Dockerfile](.github/actions/deploy-gitpod/Dockerfile)
- [.github/actions/deploy-monitoring-satellite/Dockerfile](.github/actions/deploy-monitoring-satellite/Dockerfile)
- [.github/actions/preview-create/Dockerfile](.github/actions/preview-create/Dockerfile)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/code-nightly.yml](.github/workflows/code-nightly.yml)
- [.github/workflows/ide-integration-tests.yml](.github/workflows/ide-integration-tests.yml)
- [.github/workflows/jetbrains-auto-update-template.yml](.github/workflows/jetbrains-auto-update-template.yml)
- [.github/workflows/jetbrains-integration-test.yml](.github/workflows/jetbrains-integration-test.yml)
- [.github/workflows/preview-env-check-regressions.yml](.github/workflows/preview-env-check-regressions.yml)
- [.github/workflows/preview-env-gc.yml](.github/workflows/preview-env-gc.yml)
- [.github/workflows/workspace-integration-tests.yml](.github/workflows/workspace-integration-tests.yml)

</details>



This document describes the continuous integration and continuous deployment (CI/CD) pipeline used in the Gitpod repository. The CI/CD pipeline automates building, testing, and deploying Gitpod components using GitHub Actions. For information about the installation process itself, see [Installer System](#5.3).

## Overview

The Gitpod CI/CD pipeline uses GitHub Actions to automate the software development lifecycle. The main workflow is defined in `build.yml` and orchestrates multiple jobs for building, testing, and deploying Gitpod components.

**Main Build Workflow Job Structure:**

```mermaid
flowchart TB
    subgraph "GitHub Actions Jobs"
        createRunner["create-runner"]
        configuration["configuration"]
        buildPreviewctl["build-previewctl"]
        infrastructure["infrastructure"]
        buildGitpod["build-gitpod"]
        installApp["install-app"]
        install["install"]
        monitoring["monitoring"]
        integrationTest["integration-test"]
        deleteRunner["delete-runner"]
    end

    subgraph "External Workflows"
        workspaceTests["workspace-integration-tests-main"]
        codeUpdates["ide-code-updates"]
        jbUpdates["ide-jb-updates"]
    end

    createRunner --> configuration
    configuration --> buildPreviewctl
    configuration --> buildGitpod
    buildPreviewctl --> infrastructure
    infrastructure --> install
    buildGitpod --> installApp
    install --> integrationTest
    buildGitpod --> workspaceTests
    buildGitpod --> codeUpdates
    buildGitpod --> jbUpdates
    
    integrationTest --> deleteRunner
    workspaceTests --> deleteRunner
    codeUpdates --> deleteRunner
    jbUpdates --> deleteRunner
```

The pipeline includes vulnerability scanning, security checks, and automated deployment to staging and production environments through the `gitpod-dedicated` repository.

Sources:
- [.github/workflows/build.yml:31-620]()
- [.github/workflows/build.yml:549-579]()

## Pipeline Triggers

The CI/CD pipeline can be triggered in several ways:

| Trigger Type | Description | Source File |
| --- | --- | --- |
| Pull Request | Triggered when a PR is opened or edited | [.github/workflows/build.yml:9-10]() |
| Push | Triggered on any push to the repository | [.github/workflows/build.yml:11]() |
| Manual | Can be triggered manually via `workflow_dispatch` | [.github/workflows/build.yml:12-23]() |
| Scheduled | Daily vulnerability scans at midnight UTC | [.github/workflows/build.yml:24-29]() |

**PR Configuration Options:**

The `configuration` job parses special checkboxes in PR descriptions to control build behavior:

```
[x] /werft with-preview           # Creates preview environment (preview_enable)
[x] leeway-no-cache              # Runs build without cache (build_no_cache)
[x] /werft no-test               # Skips tests during build (build_no_test)
[X] /werft with-large-vm         # Uses large VM for build (with_large_vm)
[X] /werft publish-to-npm        # Publishes packages to NPM (publish_to_npm)
[X] /werft publish-to-jb-marketplace # Publishes to JetBrains marketplace (publish_to_jbmp)
[X] /werft preemptible           # Uses preemptible instances (with_preemptible)
[x] with-integration-tests=workspace # Runs workspace integration tests
[x] with-monitoring              # Installs monitoring satellite (with_monitoring)
[x] latest-ide-version=true      # Uses latest IDE versions (latest_ide_version)
```

Sources:
- [.github/workflows/build.yml:8-29]()
- [.github/workflows/build.yml:52-67]()
- [.github/workflows/build.yml:100-107]()

## Self-Hosted Runners Infrastructure

The Gitpod CI/CD pipeline uses self-hosted GitHub runners provisioned on Google Cloud Platform (GCP) for improved performance and control.

```mermaid
flowchart LR
    subgraph "GitHub"
        Workflow["GitHub Workflow"]
    end

    subgraph "Google Cloud Platform"
        RunnerVM["Self-hosted Runner VM"]
        Container["Container Environment"]
    end

    Workflow -->|"1. Create runner"| RunnerVM
    RunnerVM -->|"2. Set up"| Container
    Container -->|"3. Run jobs"| Container
    Container -->|"4. Report results"| Workflow
    RunnerVM -->|"5. Cleanup"| RunnerVM
```

The workflow creates a VM instance in GCP at the start of each workflow run and deletes it at the end to ensure a clean environment for each run.

Sources:
- [.github/workflows/build.yml:21-28]()
- [.github/workflows/build.yml:518-536]()

## Build Configuration

The `configuration` job determines build parameters by parsing the PR body and workflow inputs. It uses GitHub Actions steps to extract checkbox values and set appropriate outputs.

**Configuration Job Flow:**

```mermaid
flowchart TB
    prDetails["8BitJonny/gh-get-current-pr@2.2.0"]
    prDiff["Check PR diff"]
    setOutputs["Set outputs step"]
    
    subgraph "Configuration Outputs"
        version["version: main-gha.{run_number}"]
        previewEnable["preview_enable: bool"]
        buildNoCache["build_no_cache: bool"]
        buildNoTest["build_no_test: bool"]
        withIntegrationTests["with_integration_tests: string"]
        imageRepoBase["image_repo_base: GCR path"]
        leewayCacheBucket["leeway_cache_bucket: GCS bucket"]
    end
    
    prDetails --> prDiff
    prDiff --> setOutputs
    setOutputs --> version
    setOutputs --> previewEnable
    setOutputs --> buildNoCache
    setOutputs --> buildNoTest
    setOutputs --> withIntegrationTests
    setOutputs --> imageRepoBase
    setOutputs --> leewayCacheBucket
```

**Key Configuration Logic:**

- **Version**: `main-gha.{github.run_number}` format for main branch builds
- **Image Repository**: `eu.gcr.io/gitpod-core-dev` for main, `eu.gcr.io/gitpod-dev-artifact` for branches
- **Cache Bucket**: `leeway-cache-main-c514a01` for main, `leeway-cache-dev-3ac8ef5` for branches
- **Preview Skip**: Skips subsequent jobs if only non-checkbox changes detected in PR edits

Sources:
- [.github/workflows/build.yml:41-107]()
- [.github/workflows/build.yml:78-93]()
- [.github/workflows/build.yml:94-107]()

## Build Process

The `build-gitpod` job executes the main build process using Leeway as the build system. It runs in a containerized environment with MySQL and Redis services.

**Build Job Container and Services:**

```mermaid
flowchart TB
    subgraph "Container Environment"
        container["eu.gcr.io/gitpod-core-dev/dev/dev-environment:main-gha.33389"]
        mysql["bitnami/mysql:8.0.33-debian-11-r24"]
        redis["redis"]
    end
    
    subgraph "Build Steps"
        setupEnv[".github/actions/setup-environment"]
        leewayVet["leeway vet --ignore-warnings"]
        preCommit["pre-commit run --show-diff-on-failure"]
        devBuild["leeway build dev:all"]
        leewayBuild["leeway build (main)"]
        vulnScan["leeway sbom scan components:needs-vuln-scan"]
    end
    
    container --> setupEnv
    mysql --> devBuild
    redis --> devBuild
    setupEnv --> leewayVet
    leewayVet --> preCommit
    preCommit --> devBuild
    devBuild --> leewayBuild
    leewayBuild --> vulnScan
```

**Leeway Build Parameters:**

The main build command uses extensive parameterization:

```bash
CI= leeway build \
  --cache $CACHE \
  $TEST \
  -Dversion=$VERSION \
  --docker-build-options network=host \
  --max-concurrent-tasks 1 \
  -DlocalAppVersion=$VERSION \
  -DpublishToNPM="${PUBLISH_TO_NPM}" \
  -DnpmPublishTrigger="${NPM_PUBLISH_TRIGGER}" \
  -DpublishToJBMarketplace="${PUBLISH_TO_JBPM}" \
  -DimageRepoBase=$IMAGE_REPO_BASE \
  --report report.html
```

**Key Build Features:**

- **Dev Build**: Builds all development components with `dev:all` target
- **Test Integration**: Includes SCM tokens for Bitbucket, GitHub, GitLab, and Azure DevOps integration tests
- **Publishing**: Conditional publishing to NPM and JetBrains Marketplace on main branch
- **Caching**: Uses remote cache in Google Cloud Storage buckets
- **Reporting**: Generates HTML build reports with size limits for GitHub summary

Sources:
- [.github/workflows/build.yml:167-316]()
- [.github/workflows/build.yml:176-189]()
- [.github/workflows/build.yml:255-316]()
- [.github/workflows/build.yml:272-299]()

## Security Scanning

The pipeline includes comprehensive vulnerability scanning using Leeway's SBOM (Software Bill of Materials) capabilities. This scanning is performed both during regular builds and in dedicated scheduled runs for ongoing security monitoring.

**Vulnerability Scanning Process:**

```mermaid
flowchart TB
    subgraph "SBOM Generation"
        leewayExport["leeway sbom export components:needs-vuln-scan"]
        sbomOutput["SBOM Files (CycloneDX format)"]
    end
    
    subgraph "Vulnerability Scanning"
        leewayScan["leeway sbom scan components:needs-vuln-scan"]
        scanOutput["Vulnerability Reports"]
        vulnStats["vulnerability-stats.json"]
    end
    
    subgraph "Scheduled Security Monitoring"
        dailySchedule["Daily 00:00 UTC trigger"]
        checkCritical["Check for Critical Vulnerabilities"]
        slackNotify["Slack Notification on Critical Findings"]
    end
    
    leewayExport --> sbomOutput
    leewayScan --> scanOutput
    scanOutput --> vulnStats
    
    dailySchedule --> checkCritical
    vulnStats --> checkCritical
    checkCritical --> slackNotify
```

**Security Scan Implementation:**

The `build-gitpod` job includes vulnerability scanning steps that:

1. **Generate SBOMs**: Export software bill of materials for components marked with `needs-vuln-scan`
2. **Scan for Vulnerabilities**: Use integrated scanning tools to identify security issues
3. **Critical Vulnerability Check**: For scheduled runs, fail the build if critical vulnerabilities are found
4. **Artifact Upload**: Store both SBOMs and vulnerability reports as GitHub artifacts

**Scheduled Security Monitoring:**

The pipeline runs daily at midnight UTC specifically for vulnerability monitoring:

```yaml
schedule:
  - cron: '0 0 * * *'
```

On scheduled runs, if critical vulnerabilities are detected, the build fails and sends Slack notifications to the security team.

Sources:
- [.github/workflows/build.yml:24-29]()
- [.github/workflows/build.yml:328-390]()
- [.github/workflows/build.yml:372-390]()
- [.github/workflows/build.yml:391-400]()
- [.github/workflows/build.yml:595-600]()

## Deployment Process

The deployment process consists of two main paths: preview environments for testing pull requests and production deployments for main branch builds.

### Preview Environments

Preview environments use the `infrastructure`, `install`, and `monitoring` jobs to create temporary Gitpod installations:

**Preview Environment Deployment Flow:**

```mermaid
flowchart TB
    subgraph "infrastructure Job"
        previewCreate[".github/actions/preview-create"]
        terraformApply["Terraform apply"]
        gceResources["GCE VM + networking"]
    end
    
    subgraph "install Job"
        deployGitpod[".github/actions/deploy-gitpod"]
        installContext["previewctl install-context"]
        deployCRDs["Deploy Gitpod CRDs"]
        installGitpod["Install Gitpod components"]
    end
    
    subgraph "monitoring Job (optional)"
        deployMonitoring[".github/actions/deploy-monitoring-satellite"]
        monitoringSatellite["Monitoring components"]
    end
    
    previewCreate --> terraformApply
    terraformApply --> gceResources
    gceResources --> deployGitpod
    deployGitpod --> installContext
    installContext --> deployCRDs
    deployCRDs --> installGitpod
    installGitpod --> deployMonitoring
    deployMonitoring --> monitoringSatellite
```

**Preview Environment Configuration:**

- **Infrastructure Provider**: GCE (Google Compute Engine)
- **VM Size**: Configurable via `with_large_vm` option
- **Preemptible**: Configurable via `with_preemptible` option  
- **Naming**: Uses branch name or `preview_name` input
- **Monitoring**: Optional monitoring satellite deployment

### Production Deployment

The `install-app` job triggers deployments to staging and production environments via the `gitpod-dedicated` repository:

**Production Deployment Trigger:**

```mermaid
flowchart TB
    mainBuild["Main Branch Build Success"]
    appAuth["gitpod-io/gh-app-auth@v0.1"]
    createWorkflowDispatch["github.rest.actions.createWorkflowDispatch"]
    
    subgraph "gitpod-dedicated Repository"
        installAppWorkflow["install-app.yaml"]
        stagingEnv["Staging Environment"]
        productionEnv["Production Environment"]
    end
    
    mainBuild --> appAuth
    appAuth --> createWorkflowDispatch
    createWorkflowDispatch --> installAppWorkflow
    installAppWorkflow --> stagingEnv
    installAppWorkflow --> productionEnv
```

**Production Deployment Parameters:**

The `install-app` job uses GitHub App authentication to trigger deployments with:

- **Version**: Build version tag (`main-gha.{run_number}`)
- **Repository**: Source repository URL  
- **Commit**: SHA of the triggering commit
- **Environment**: Both `staging` and `production` (matrix strategy)

Sources:
- [.github/workflows/build.yml:137-165]()
- [.github/workflows/build.yml:456-488]()
- [.github/workflows/build.yml:490-511]()
- [.github/workflows/build.yml:401-433]()

## Integration Testing

The CI/CD pipeline includes multiple integration testing workflows that validate different aspects of the Gitpod platform functionality.

### Build Workflow Integration Tests

The main `build.yml` workflow includes an `integration-test` job that runs when `with_integration_tests` is specified:

**Integration Test Execution:**

```mermaid
flowchart TB
    subgraph "integration-test Job"
        integrationTestsAction[".github/actions/integration-tests"]
        testSuiteInput["test_suite input parameter"]
        previewNameInput["preview_name for target environment"]
        goJunitReport["go-junit-report test output"]
    end
    
    subgraph "Test Configuration"
        testSuite["test_suite: workspace|ide|smoke"]
        previewName["preview_name: target environment"]
        githubToken["github_token for API access"]
        latestIDE["latest_ide_version flag"]
        slackWebhook["notify_slack_webhook (optional)"]
    end
    
    integrationTestsAction --> testSuiteInput
    testSuiteInput --> testSuite
    integrationTestsAction --> previewNameInput
    previewNameInput --> previewName
```

### Dedicated Integration Test Workflows

The pipeline includes dedicated workflows for comprehensive testing:

| Workflow | Purpose | Schedule | Test Location |
| --- | --- | --- | --- |
| `workspace-integration-tests.yml` | Workspace functionality | 3:00 & 12:00 UTC daily | `test/tests/workspace` |
| `ide-integration-tests.yml` | IDE functionality (VS Code, JetBrains, SSH) | 3:00 UTC daily | `test/tests/ide` |
| `preview-env-check-regressions.yml` | Smoke tests for main builds | After main build | `test/tests/smoke-test` |

**Workspace Integration Tests Flow:**

```mermaid
flowchart TB
    subgraph "workspace-integration-tests.yml"
        configJob["configuration job"]
        infraJob["infrastructure job"]
        checkJob["check job"]
        deleteJob["delete job"]
    end
    
    subgraph "Test Execution"
        deployGitpod[".github/actions/deploy-gitpod"]
        integrationTests[".github/actions/integration-tests"]
        testResults["Go test results with JUnit output"]
        slackNotification["Slack notification on results"]
    end
    
    configJob --> infraJob
    infraJob --> deployGitpod
    deployGitpod --> checkJob
    checkJob --> integrationTests
    integrationTests --> testResults
    testResults --> slackNotification
    checkJob --> deleteJob
```

**Test Infrastructure Management:**

All integration test workflows include:

- **Environment Creation**: Automated preview environment provisioning
- **Test Execution**: Go-based test suites with JUnit reporting  
- **Result Reporting**: GitHub test summaries and optional Slack notifications
- **Cleanup**: Automatic environment deletion after test completion

Sources:
- [.github/workflows/build.yml:513-547]()
- [.github/workflows/workspace-integration-tests.yml:1-218]()
- [.github/workflows/ide-integration-tests.yml:1-249]()
- [.github/workflows/preview-env-check-regressions.yml:1-205]()
- [.github/workflows/workspace-integration-tests.yml:172-184]()
- [.github/workflows/ide-integration-tests.yml:148-201]()

## Preview Environment Management

The CI/CD pipeline includes automated lifecycle management for preview environments to optimize resource usage and prevent environment sprawl.

### Garbage Collection System

**Preview Environment Garbage Collection:**

```mermaid
flowchart TB
    subgraph "preview-env-gc.yml Workflow"
        schedule["Cron: 0 */4 * * * (every 4 hours)"]
        staleJob["stale job"]
        deleteJob["delete job"]
    end
    
    subgraph "Stale Detection Process"
        previewctl["previewctl list stale"]
        staleJson["JSON array of stale environment names"]
        matrixStrategy["Matrix strategy for parallel deletion"]
    end
    
    subgraph "Cleanup Actions"
        deletePreview[".github/actions/delete-preview"]
        terraformDestroy["Terraform destroy infrastructure"]
        gcpCleanup["GCP resource cleanup"]
    end
    
    schedule --> staleJob
    staleJob --> previewctl
    previewctl --> staleJson
    staleJson --> matrixStrategy
    matrixStrategy --> deleteJob
    deleteJob --> deletePreview
    deletePreview --> terraformDestroy
    terraformDestroy --> gcpCleanup
```

**Garbage Collection Features:**

- **Automated Detection**: Uses `previewctl list stale` to identify environments to clean up
- **Parallel Deletion**: Matrix strategy enables concurrent cleanup of multiple environments
- **Scheduled Execution**: Runs every 4 hours to maintain clean resource state
- **Complete Cleanup**: Removes both Kubernetes resources and underlying GCP infrastructure

### Manual Environment Management

Preview environments can also be managed manually through:

- **On-demand Creation**: PR checkbox `[x] /werft with-preview` 
- **Manual Deletion**: Workflow dispatch on `preview-env-gc.yml`
- **Debug Controls**: Skip deployment (`skip_deploy`) and skip deletion (`skip_delete`) options in test workflows

Sources:
- [.github/workflows/preview-env-gc.yml:1-81]()
- [.github/workflows/preview-env-gc.yml:35-45]()
- [.github/workflows/preview-env-gc.yml:47-67]()

## IDE Update Automation

The CI/CD pipeline includes automated systems for keeping IDE integrations up to date with the latest releases.

### JetBrains IDE Updates

**JetBrains Update Automation:**

```mermaid
flowchart TB
    subgraph "jetbrains-auto-update-template.yml"
        productInputs["productId and productCode inputs"]
        updateJob["update-jetbrains job"]
        findTarget["Find Nightly Target step"]
        leewayBuild["Leeway build step"]
    end
    
    subgraph "Update Process"
        jbScript["components/ide/gha-update-image/index-jb-nightly.ts"]
        buildNumber["Extract buildNumber and jbBackendVersion"]
        conditionalBuild["Build only if not in cache"]
        slackNotify["Slack notification on updates"]
    end
    
    productInputs --> updateJob
    updateJob --> findTarget
    findTarget --> jbScript
    jbScript --> buildNumber
    buildNumber --> leewayBuild
    leewayBuild --> conditionalBuild
    conditionalBuild --> slackNotify
```

**JetBrains Update Features:**

- **Automated Detection**: Checks for new nightly builds of JetBrains IDEs
- **Conditional Building**: Only builds if cache miss detected via `--dry-run`
- **Multi-IDE Support**: Template workflow supports IntelliJ, GoLand, PyCharm, etc.
- **Notification System**: Slack alerts when new IDE versions are built

### VS Code Updates

**VS Code Nightly Builds:**

```mermaid
flowchart TB
    subgraph "code-nightly.yml"
        dailySchedule["Cron: 0 0 * * * (daily midnight)"]
        buildCode["Build VS Code step"]
        codeCommit["Fetch latest gp-code/main commit"]
        codeVersion["Extract version from package.json"]
    end
    
    subgraph "Build Process"
        leewayBuild["leeway build .:docker-nightly"]
        codeQuality["codeQuality=insider"]
        nightlyTag["version=nightly"]
        imageRepo["Push to appropriate GCR"]
    end
    
    dailySchedule --> buildCode
    buildCode --> codeCommit
    codeCommit --> codeVersion
    codeVersion --> leewayBuild
    leewayBuild --> codeQuality
    leewayBuild --> nightlyTag
    leewayBuild --> imageRepo
```

The VS Code nightly build workflow automatically tracks the latest commit from the `gitpod-io/openvscode-server` repository and builds updated container images.

Sources:
- [.github/workflows/jetbrains-auto-update-template.yml:1-93]()
- [.github/workflows/code-nightly.yml:1-71]()
- [.github/workflows/jetbrains-auto-update-template.yml:41-69]()
- [.github/workflows/code-nightly.yml:29-48]()

## Specialized Testing Workflows

The pipeline includes specialized workflows for testing specific integrations and components.

### JetBrains Integration Testing

**JetBrains Smoke Test Workflow:**

```mermaid
flowchart TB
    subgraph "jetbrains-integration-test.yml"
        workflowDispatch["Manual trigger with parameters"]
        jetbrainsTest["jetbrains-smoke-test-linux job"]
        testParams["secret_gateway_link, secret_access_token, secret_endpoint"]
    end
    
    subgraph "Test Environment Setup"
        container["dev-environment container"]
        xvfbService["Xvfb display server"]
        ffmpegRecording["FFmpeg video recording"]
    end
    
    subgraph "Test Execution"
        leewayTest["leeway run dev/jetbrains-test:test-stable|latest"]
        gradleCache["Gradle cache management"]
        pluginVerifier["JetBrains Plugin Verifier"]
        videoArtifacts["Upload video artifacts"]
    end
    
    workflowDispatch --> jetbrainsTest
    jetbrainsTest --> container
    container --> xvfbService
    xvfbService --> ffmpegRecording
    ffmpegRecording --> leewayTest
    leewayTest --> gradleCache
    gradleCache --> pluginVerifier
    pluginVerifier --> videoArtifacts
```

**JetBrains Test Features:**

- **Manual Triggering**: Requires specific gateway links and tokens for testing
- **Video Recording**: Captures test execution for debugging
- **Plugin Verification**: Uses JetBrains Plugin Verifier for compatibility testing
- **Multiple IDE Support**: Tests against different JetBrains IDEs based on product parameter

Sources:
- [.github/workflows/jetbrains-integration-test.yml:1-138]()
- [.github/workflows/jetbrains-integration-test.yml:92-115]()
- [.github/workflows/jetbrains-integration-test.yml:116-126]()

## Pipeline Infrastructure

The CI/CD pipeline relies on several services and tools:

| Service/Tool | Purpose |
| --- | --- |
| GitHub Actions | Workflow automation platform |
| GCP | Infrastructure for self-hosted runners and preview environments |
| Leeway | Build system for Gitpod components |
| Trivy | Container security scanning |
| Docker | Container building and running |
| Kubernetes | Deployment target for preview environments |
| previewctl | CLI tool for managing preview environments |

The pipeline is designed to be robust, scalable, and secure, with various safeguards to ensure that only tested and secure code is deployed to production environments.

Sources:
- [.github/workflows/build.yml:108]()
- [.github/workflows/build.yml:21-28]()
- [.github/workflows/build.yml:214-221]()
- [.github/workflows/build.yml:335]()

---

# Page: Preview Environments and Deployment

# Preview Environments and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.werft/jobs/build/public-api/personal-access-token-signing-key.yaml](.werft/jobs/build/public-api/personal-access-token-signing-key.yaml)
- [dev/preview/workflow/preview/deploy-gitpod.sh](dev/preview/workflow/preview/deploy-gitpod.sh)

</details>



Preview environments are isolated, ephemeral instances of Gitpod deployed through an automated system for testing and validation of changes. This page explains the Werft-based deployment system and how preview environments are created, configured, and managed within the development workflow.

For information about the CI/CD pipeline, see [CI/CD Pipeline](#5.1). For details on the core installer system, see [Installer System](#5.3).

## Overview

The preview environment deployment system provides automated provisioning of complete Gitpod installations for testing purposes. The system is built around the `deploy-gitpod.sh` script which orchestrates the entire deployment process from infrastructure creation to application configuration.

Preview environments serve multiple purposes:

1. Testing changes in pull requests before merge
2. Running automated integration tests
3. Validating new features in isolated environments  
4. Reproducing and debugging issues
5. Performance and load testing

Each preview environment consists of a Kubernetes (K3s) cluster running on a Google Compute Engine (GCE) virtual machine with a complete Gitpod installation, including all core services, supporting infrastructure, and optional monitoring tools.

## Lifecycle

The preview environment lifecycle includes creation, usage, and deletion phases.

```mermaid
flowchart TB
    subgraph "Creation Triggers"
        PR["Pull Request with [x] /werft with-preview"]
        Manual["Manual workflow_dispatch"]
        IntTests["Scheduled Integration Tests"]
    end
    
    subgraph "Creation Process"
        Config["Configuration Job"]
        BuildPreviewctl["Build previewctl Tool"]
        Infra["Create Infrastructure"]
        Deploy["Deploy Gitpod"]
        Monitor["Deploy Monitoring (Optional)"]
    end
    
    subgraph "Usage Phase"
        Testing["Integration Testing"]
        ManualTesting["Manual Testing & Validation"]
    end
    
    subgraph "Cleanup"
        Manual_Delete["Manual Deletion"]
        Auto_GC["Automatic Garbage Collection"]
    end
    
    PR --> Config
    Manual --> Config
    IntTests --> Config
    
    Config --> BuildPreviewctl
    BuildPreviewctl --> Infra
    Infra --> Deploy
    Deploy --> Monitor
    
    Monitor --> Testing
    Monitor --> ManualTesting
    
    Testing --> Manual_Delete
    ManualTesting --> Manual_Delete
    Testing --> Auto_GC
    ManualTesting --> Auto_GC
```

Sources: [.github/workflows/build.yml:96-162](), [.github/workflows/workspace-integration-tests.yml:59-163](), [.github/workflows/preview-env-gc.yml:16-48]()

## Architecture

A preview environment consists of multiple components running on a Kubernetes cluster.

```mermaid
flowchart TB
    subgraph "Infrastructure"
        VM["GCE Virtual Machine"]
        K3s["Kubernetes (K3s) Cluster"]
        VM --> K3s
    end
    
    subgraph "Core Gitpod Components"
        Server["server Deployment"]
        Dashboard["dashboard Deployment"]
        WSManager["ws-manager-mk2 Deployment"]
        WSProxy["ws-proxy Deployment"]
        IDEProxy["ide-proxy Deployment"]
        IDEService["ide-service Deployment"]
    end
    
    subgraph "Supporting Services"
        MySQL["mysql StatefulSet"]
        Redis["redis Deployment"]
        RegistryFacade["registry-facade DaemonSet"]
        WSDaemon["ws-daemon DaemonSet"]
        AgentSmith["agent-smith DaemonSet"]
        PublicAPI["public-api-server Deployment"]
        ImageBuilder["image-builder-mk3 Deployment"]
        ContentService["content-service Deployment"]
        BlobServe["blobserve Deployment"]
        SpiceDB["spicedb Deployment"]
        Usage["usage Deployment"]
    end
    
    subgraph "Optional Monitoring"
        FluentBit["fluent-bit Deployment"]
        Prometheus["prometheus Deployment"]
        Grafana["grafana Deployment"]
        OTelCollector["otel-collector Deployment"]
    end
    
    K3s --> Server
    K3s --> Dashboard
    K3s --> WSManager
    K3s --> WSProxy
    K3s --> IDEProxy
    K3s --> IDEService
    K3s --> MySQL
    K3s --> Redis
    K3s --> RegistryFacade
    K3s --> WSDaemon
    K3s --> AgentSmith
    K3s --> PublicAPI
    K3s --> ImageBuilder
    K3s --> ContentService
    K3s --> BlobServe
    K3s --> SpiceDB
    K3s --> Usage
    K3s --> FluentBit
    K3s --> Prometheus
    K3s --> Grafana
    K3s --> OTelCollector
```

Sources: [dev/preview/workflow/preview/deploy-gitpod.sh:555-557]()

## Deployment System Architecture

The preview environment deployment system is orchestrated through GitHub Actions workflows that coordinate infrastructure provisioning and Gitpod installation.

### Deployment Workflow Architecture

```mermaid
flowchart TB
    subgraph "GitHub Actions Orchestration"
        BuildYML[".github/workflows/build.yml"]
        ConfigJob["configuration job"]
        BuildPreviewctlJob["build-previewctl job"] 
        InfraJob["infrastructure job"]
        InstallJob["install job"]
        MonitoringJob["monitoring job (optional)"]
        TestJob["integration-test job (optional)"]
        DeleteJob["delete job"]
    end
    
    subgraph "Deployment Scripts"
        PreviewCreateAction[".github/actions/preview-create"]
        DeployGitpodAction[".github/actions/deploy-gitpod"]
        DeployMonitoringAction[".github/actions/deploy-monitoring-satellite"]
        DeletePreviewAction[".github/actions/delete-preview"]
        
        PreviewctlCLI["previewctl CLI"]
        DeployGitpodScript["deploy-gitpod.sh"]
        MonitoringScript["deploy-monitoring-satellite.sh"]
        PostProcessScript["post-process.sh"]
    end
    
    subgraph "Core Tools"
        InstallerBinary["installer binary"]
        KubectlCLI["kubectl CLI"]
        LeewayBuild["leeway build system"]
        VersionsYAML["versions.yaml"]
    end
    
    BuildYML --> ConfigJob
    ConfigJob --> BuildPreviewctlJob
    BuildPreviewctlJob --> InfraJob
    InfraJob --> InstallJob
    InstallJob --> MonitoringJob
    MonitoringJob --> TestJob
    TestJob --> DeleteJob
    
    InfraJob --> PreviewCreateAction
    InstallJob --> DeployGitpodAction
    MonitoringJob --> DeployMonitoringAction
    DeleteJob --> DeletePreviewAction
    
    PreviewCreateAction --> PreviewctlCLI
    DeployGitpodAction --> DeployGitpodScript
    DeployGitpodScript --> PostProcessScript
    DeployGitpodScript --> InstallerBinary
    DeployGitpodScript --> KubectlCLI
    DeployGitpodScript --> LeewayBuild
    DeployGitpodScript --> VersionsYAML
    DeployMonitoringAction --> MonitoringScript
    DeletePreviewAction --> PreviewctlCLI
```

Sources: [.github/workflows/build.yml:97-161](), [.github/actions/preview-create/entrypoint.sh:1-22](), [.github/actions/deploy-gitpod/entrypoint.sh:1-46](), [.github/actions/deploy-monitoring-satellite/entrypoint.sh:1-27](), [dev/preview/workflow/preview/deploy-gitpod.sh:1-581]()

### Gitpod Deployment Process

The `deploy-gitpod.sh` script implements the core deployment logic with several distinct phases:

```mermaid
flowchart TB
    subgraph "Prerequisites Phase"
        VersionsCheck["Check /tmp/versions.yaml"]
        InstallerCheck["Check installer binary"]
        CertCopy["copyCachedCertificate()"]
        ImagePullSecret["refreshImagePullSecret()"]
        FluentBitInstall["installFluentBit()"]
    end
    
    subgraph "Configuration Phase"
        ConfigInit["installer config init"]
        BlockNewUsers["blockNewUsers configuration"]
        ConfigureMetadata["configureMetadata()"]
        ConfigureRegistry["configureContainerRegistry()"]
        ConfigureDomain["configureDomain()"]
        ConfigureWorkspaces["configureWorkspaces()"]
        ConfigureAuth["configureAuthProviders()"]
        ConfigureStripe["configureStripeAPIKeys()"]
        ConfigureSSH["configureSSHGateway()"]
        ConfigureUsage["configureUsage()"]
    end
    
    subgraph "Deployment Phase"
        ValidateConfig["installer validate config"]
        RenderManifests["installer render"]
        PostProcess["post-process.sh"]
        ApplyManifests["kubectl apply via diff-apply()"]
        WaitForPods["Wait for deployments/statefulsets"]
        AddSmithToken["Add agent smith token"]
    end
    
    VersionsCheck --> InstallerCheck
    InstallerCheck --> CertCopy
    CertCopy --> ImagePullSecret
    ImagePullSecret --> FluentBitInstall
    
    FluentBitInstall --> ConfigInit
    ConfigInit --> BlockNewUsers
    BlockNewUsers --> ConfigureMetadata
    ConfigureMetadata --> ConfigureRegistry
    ConfigureRegistry --> ConfigureDomain
    ConfigureDomain --> ConfigureWorkspaces
    ConfigureWorkspaces --> ConfigureAuth
    ConfigureAuth --> ConfigureStripe
    ConfigureStripe --> ConfigureSSH
    ConfigureSSH --> ConfigureUsage
    
    ConfigureUsage --> ValidateConfig
    ValidateConfig --> RenderManifests
    RenderManifests --> PostProcess
    PostProcess --> ApplyManifests
    ApplyManifests --> WaitForPods
    WaitForPods --> AddSmithToken
```

Sources: [dev/preview/workflow/preview/deploy-gitpod.sh:117-581]()

## Configuration Management

The deployment system uses a sophisticated configuration management approach that prepares installer configuration through multiple stages.

### Configuration Generation Process

```mermaid
flowchart TB
    subgraph "Input Sources"
        VersionsYAML["/tmp/versions.yaml"]
        InstallerBinary["installer binary"]
        PreviewName["PREVIEW_NAME"]
        GCPSecrets["GCP Secret Manager"]
        EnvVars["Environment Variables"]
    end
    
    subgraph "Configuration Generation"
        ConfigInit["installer --debug-version-file=/tmp/versions.yaml config init"]
        ConfigPath["INSTALLER_CONFIG_PATH"]
        YQModifications["yq modifications"]
    end
    
    subgraph "Configuration Sections"
        BlockUsers["blockNewUsers.yaml"]
        Metadata["metadata.shortname"] 
        Certificate["certificate.name"]
        ContainerRegistry["containerRegistry configuration"]
        Domain["domain configuration"]
        WorkspaceClasses["workspace classes (g1-standard, g1-small, g1-large)"]
        AuthProviders["authProviders from GCP secrets"]
        StripeKeys["Stripe API keys"]
        SSHGateway["SSH gateway certificates"]
        Analytics["analytics.writer = segment"]
        SpiceDB["spicedb configuration"]
        UsageTracking["usage tracking configuration"]
    end
    
    subgraph "Validation and Rendering"
        ValidateConfig["installer validate config"]
        RenderManifests["installer render --use-experimental-config"]
        KubernetesYAML["k8s.yaml manifests"]
    end
    
    VersionsYAML --> ConfigInit
    InstallerBinary --> ConfigInit
    ConfigInit --> ConfigPath
    PreviewName --> YQModifications
    GCPSecrets --> YQModifications
    EnvVars --> YQModifications
    
    ConfigPath --> YQModifications
    
    YQModifications --> BlockUsers
    YQModifications --> Metadata
    YQModifications --> Certificate
    YQModifications --> ContainerRegistry
    YQModifications --> Domain
    YQModifications --> WorkspaceClasses
    YQModifications --> AuthProviders
    YQModifications --> StripeKeys
    YQModifications --> SSHGateway
    YQModifications --> Analytics
    YQModifications --> SpiceDB
    YQModifications --> UsageTracking
    
    WorkspaceClasses --> ValidateConfig
    UsageTracking --> ValidateConfig
    ValidateConfig --> RenderManifests
    RenderManifests --> KubernetesYAML
```

Sources: [dev/preview/workflow/preview/deploy-gitpod.sh:140-494]()

### Workspace Class Configuration

The deployment script configures three workspace classes with specific resource allocations:

| Workspace Class | CPU Request | Memory Request | Storage Limit | Description |
|----------------|-------------|----------------|---------------|-------------|
| `g1-standard` | 100m | 128Mi | 10Gi | Default workspace class |
| `g1-small` | 100m | 128Mi | 5Gi | Small workspace class |
| `g1-large` | 100m | 16Gi | 50Gi | Large workspace class |

Sources: [dev/preview/workflow/preview/deploy-gitpod.sh:218-235]()

## Deployment Configuration Options

The deployment system supports extensive customization through environment variables and configuration flags that control various aspects of the Gitpod installation.

### Core Configuration Categories

| Category | Configuration | Implementation | Line Reference |
|----------|--------------|---------------|----------------|
| Authentication | Auth Providers | `gcloud secrets` → `kubectl create secret` → `yq w authProviders` | [257-281]() |
| Billing | Stripe API Keys | `stripe-api-keys` secret → `experimental.webapp.server.StripeSecret` | [292-305]() |
| Analytics | Segment Integration | `GITPOD_ANALYTICS=segment` → `analytics.writer` + proxy config | [397-429]() |
| Workspace Classes | Resource Limits | `yq w experimental.workspace.classes` for g1-standard/small/large | [195-235]() |
| Container Registry | External Registry | `GITPOD_CONTAINER_REGISTRY_URL` → `containerRegistry.external` | [170-177]() |
| Feature Flags | Workspace Features | `GITPOD_WORKSPACE_FEATURE_FLAGS` → `/tmp/defaultFeatureFlags` | [504-510]() |
| Authorization | SpiceDB | `spicedb-secret` + `experimental.webapp.spicedb.enabled` | [432-447]() |
| SSH Access | Gateway Keys | `host-key` + `ssh-ca` secrets → `sshGatewayHostKey/CAKey` | [325-349]() |
| Usage Tracking | Billing System | `experimental.webapp.usage` with schedule and limits | [353-364]() |
| Domain | Preview URL | `DOMAIN=${PREVIEW_NAME}.preview.gitpod-dev.com` | [181-182]() |

Sources: [dev/preview/workflow/preview/deploy-gitpod.sh:147-466]()

### Secret Management Integration

The deployment system integrates with Google Cloud Secret Manager for sensitive configuration:

```mermaid
flowchart LR
    subgraph "GCP Secret Manager"
        AuthProvidersSecret["preview-envs-authproviders"]
        StripeSecret["stripe-api-keys"] 
        LinkedInSecret["linked-in"]
        HostKeySecret["host-key"]
        SSHCASecret["ssh-ca"]
        SpiceDBSecret["spicedb-secret"]
        SegmentSecret["segment-staging-write-key"]
    end
    
    subgraph "Kubernetes Secrets"
        AuthProviderSecrets["providerId secrets"]
        StripeK8sSecret["stripe-api-keys"]
        LinkedInK8sSecret["linked-in"]
        HostKeyK8sSecret["host-key"]
        SSHCASecretK8s["ssh-ca"]
        SpiceDBK8sSecret["spicedb-secret"]
    end
    
    subgraph "Installer Configuration"
        AuthProvidersConfig["authProviders[key].name"]
        StripeConfig["experimental.webapp.server.StripeSecret"]
        LinkedInConfig["experimental.webapp.server.linkedInSecret"]
        SSHHostConfig["sshGatewayHostKey.name"]
        SSHCAConfig["sshGatewayCAKey.name"]
        SpiceDBConfig["experimental.webapp.spicedb.secretRef"]
        AnalyticsConfig["analytics.segmentKey"]
    end
    
    AuthProvidersSecret --> AuthProviderSecrets
    StripeSecret --> StripeK8sSecret
    LinkedInSecret --> LinkedInK8sSecret
    HostKeySecret --> HostKeyK8sSecret
    SSHCASecret --> SSHCASecretK8s
    SpiceDBSecret --> SpiceDBK8sSecret
    
    AuthProviderSecrets --> AuthProvidersConfig
    StripeK8sSecret --> StripeConfig
    LinkedInK8sSecret --> LinkedInConfig
    HostKeyK8sSecret --> SSHHostConfig
    SSHCASecretK8s --> SSHCAConfig
    SpiceDBK8sSecret --> SpiceDBConfig
    SegmentSecret --> AnalyticsConfig
```

Sources: [dev/preview/workflow/preview/deploy-gitpod.sh:259-448]()

### Pull Request Options

When creating a pull request, you can specify different options for the preview environment by adding checkboxes in the PR description:

| Checkbox | Description |
|----------|-------------|
| `[x] /werft with-preview` | Enable preview environment creation |
| `[x] /werft with-large-vm` | Use a larger VM for the preview environment |
| `[x] /werft preemptible` | Use preemptible VMs (cheaper but may be terminated) |
| `[x] with-monitoring` | Install monitoring satellite |
| `[x] analytics=segment` | Enable Segment analytics |
| `[x] with-dedicated-emulation` | Enable dedicated installation emulation |
| `[x] workspace-feature-flags=flag1 flag2` | Add workspace feature flags |

Sources: [.github/pull_request_template.md:27-67](), [.github/workflows/build.yml:38-57]()

## Creating and Managing Preview Environments

### Automatically via Pull Requests

1. Create a pull request
2. Add `[x] /werft with-preview` to the PR description
3. GitHub Actions will automatically create a preview environment

### Manually via GitHub Actions

Preview environments can be created manually by triggering the appropriate workflow:

1. Navigate to the repository's Actions tab
2. Select "Preview environment regression check" workflow
3. Click "Run workflow"
4. Provide the required parameters:
   - Name: A unique name for the preview environment
   - Version: The version of Gitpod to install

### Accessing Preview Environments

Once created, a preview environment is accessible at:
```
https://{preview-name}.preview.gitpod-dev.com
```

### Deleting Preview Environments

Preview environments can be deleted:

1. **Automatically** after integration tests complete
2. **Via garbage collection** by the periodic `preview-env-gc.yml` workflow that removes stale environments
3. **Manually** by triggering the "Preview environment delete" workflow

Sources: [.github/workflows/preview-env-delete.yml:1-48](), [.github/workflows/preview-env-gc.yml:1-81]()

## Integration Testing

Preview environments are commonly used for integration testing. These tests verify that Gitpod functions properly with the changes being proposed.

### Types of Integration Tests

1. **Workspace Tests**: Test workspace functionality
2. **IDE Tests**: Test IDE integrations (VS Code, JetBrains, SSH)
3. **Smoke Tests**: Basic functionality tests to catch regressions

Sources: [.github/workflows/workspace-integration-tests.yml:165-201](), [.github/workflows/ide-integration-tests.yml:148-201](), [.github/workflows/preview-env-check-regressions.yml:114-151]()

## Monitoring

Preview environments can include monitoring tools to help debug issues.

### Monitoring Components

1. **Fluent Bit**: Log collection and forwarding
2. **Prometheus**: Metrics collection
3. **Grafana**: Metrics visualization
4. **OpenTelemetry Collector**: Distributed tracing

Sources: [dev/preview/workflow/preview/deploy-monitoring-satellite.sh:29-100](), [dev/preview/workflow/config/monitoring-satellite.yaml:1-46]()

## Troubleshooting

Common issues with preview environments and their solutions:

1. **Preview creation fails**: Check GitHub Actions logs for details
2. **Infrastructure provisioning fails**: Verify GCP credentials and permissions
3. **Gitpod deployment fails**: Check the Kubernetes logs and events
4. **Integration tests fail**: Review test logs for specific errors

## Conclusion

Preview environments provide an essential tool for testing and validating changes to Gitpod before they are merged. They create isolated environments that closely mimic production, allowing for comprehensive testing and validation.

Sources: [.github/workflows/build.yml:97-183](), [dev/preview/workflow/preview/deploy-gitpod.sh:1-573](), [.github/workflows/workspace-integration-tests.yml:1-218](), [.github/workflows/ide-integration-tests.yml:1-249]()

---

# Page: Installer System

# Installer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/blobserve/go.mod](components/blobserve/go.mod)
- [components/blobserve/go.sum](components/blobserve/go.sum)
- [components/common-go/baseserver/metrics.go](components/common-go/baseserver/metrics.go)
- [components/image-builder-bob/go.mod](components/image-builder-bob/go.mod)
- [components/image-builder-bob/go.sum](components/image-builder-bob/go.sum)
- [components/image-builder-mk3/go.mod](components/image-builder-mk3/go.mod)
- [components/image-builder-mk3/go.sum](components/image-builder-mk3/go.sum)
- [components/public-api-server/cmd/root.go](components/public-api-server/cmd/root.go)
- [components/public-api-server/cmd/run.go](components/public-api-server/cmd/run.go)
- [components/public-api/go/config/config.go](components/public-api/go/config/config.go)
- [components/registry-facade/go.mod](components/registry-facade/go.mod)
- [components/registry-facade/go.sum](components/registry-facade/go.sum)
- [components/server/go/BUILD.yaml](components/server/go/BUILD.yaml)
- [components/server/go/go.sum](components/server/go/go.sum)
- [components/server/go/pkg/lib/cookie.go](components/server/go/pkg/lib/cookie.go)
- [components/server/src/config.ts](components/server/src/config.ts)
- [components/ws-daemon/go.mod](components/ws-daemon/go.mod)
- [components/ws-daemon/go.sum](components/ws-daemon/go.sum)
- [components/ws-daemon/seccomp-profile-installer/go.mod](components/ws-daemon/seccomp-profile-installer/go.mod)
- [install/installer/go.mod](install/installer/go.mod)
- [install/installer/go.sum](install/installer/go.sum)
- [install/installer/pkg/components/auth/config.go](install/installer/pkg/components/auth/config.go)
- [install/installer/pkg/components/auth/config_test.go](install/installer/pkg/components/auth/config_test.go)
- [install/installer/pkg/components/public-api-server/configmap.go](install/installer/pkg/components/public-api-server/configmap.go)
- [install/installer/pkg/components/public-api-server/configmap_test.go](install/installer/pkg/components/public-api-server/configmap_test.go)
- [install/installer/pkg/components/public-api-server/constants.go](install/installer/pkg/components/public-api-server/constants.go)
- [install/installer/pkg/components/public-api-server/deployment.go](install/installer/pkg/components/public-api-server/deployment.go)
- [install/installer/pkg/components/public-api-server/deployment_test.go](install/installer/pkg/components/public-api-server/deployment_test.go)
- [install/installer/pkg/components/public-api-server/networkpolicy.go](install/installer/pkg/components/public-api-server/networkpolicy.go)
- [install/installer/pkg/components/public-api-server/networkpolicy_test.go](install/installer/pkg/components/public-api-server/networkpolicy_test.go)
- [install/installer/pkg/components/public-api-server/objects.go](install/installer/pkg/components/public-api-server/objects.go)
- [install/installer/pkg/components/public-api-server/objects_test.go](install/installer/pkg/components/public-api-server/objects_test.go)
- [install/installer/pkg/components/public-api-server/rolebinding.go](install/installer/pkg/components/public-api-server/rolebinding.go)
- [install/installer/pkg/components/public-api-server/service.go](install/installer/pkg/components/public-api-server/service.go)
- [install/installer/pkg/components/server/configmap.go](install/installer/pkg/components/server/configmap.go)
- [install/installer/pkg/components/server/configmap_test.go](install/installer/pkg/components/server/configmap_test.go)
- [install/installer/pkg/components/server/constants.go](install/installer/pkg/components/server/constants.go)
- [install/installer/pkg/components/server/deployment.go](install/installer/pkg/components/server/deployment.go)
- [install/installer/pkg/components/server/types.go](install/installer/pkg/components/server/types.go)
- [install/installer/pkg/config/v1/experimental/experimental.go](install/installer/pkg/config/v1/experimental/experimental.go)

</details>



The Installer System is Gitpod's Kubernetes-native deployment orchestrator that generates and manages all Kubernetes resources required to run a Gitpod installation. It provides configuration management, component templating, and deployment coordination for the entire Gitpod platform across different environments and installation types.

For information about the broader CI/CD pipeline that uses the installer, see [CI/CD Pipeline](#5.1). For details about preview environment management, see [Preview Environments and Deployment](#5.2).

## Architecture Overview

The installer follows a configuration-driven approach where high-level installation parameters are transformed into complete Kubernetes manifests for all Gitpod components. It acts as the bridge between user-defined configuration and the complex orchestration required to deploy a distributed development environment platform.

### Installer System Architecture

```mermaid
graph TB
    subgraph "Input Sources"
        InstallConfig["Installation Config<br/>config.yaml"]
        ExpConfig["Experimental Config<br/>experimental.Config"]
        VersionManifest["Version Manifest<br/>Component Versions"]
    end
    
    subgraph "Installer Core"
        RenderContext["RenderContext<br/>Central State"]
        ComponentRegistry["Component Registry<br/>Available Components"]
        ConfigProcessor["Config Processor<br/>Validation & Merging"]
    end
    
    subgraph "Component Generators"
        ServerGen["server.configmap()<br/>server.deployment()"]
        PublicAPIGen["public-api-server.configmap()<br/>public-api-server.deployment()"]
        DatabaseGen["Database Components"]
        WorkspaceGen["Workspace Components"]
        ProxyGen["Proxy Components"]
    end
    
    subgraph "Output"
        K8sManifests["Kubernetes Manifests<br/>Deployments, ConfigMaps,<br/>Services, Secrets"]
        HelmCharts["Helm Chart Integration"]
    end
    
    InstallConfig --> RenderContext
    ExpConfig --> RenderContext
    VersionManifest --> RenderContext
    
    RenderContext --> ConfigProcessor
    ConfigProcessor --> ComponentRegistry
    
    ComponentRegistry --> ServerGen
    ComponentRegistry --> PublicAPIGen
    ComponentRegistry --> DatabaseGen
    ComponentRegistry --> WorkspaceGen
    ComponentRegistry --> ProxyGen
    
    ServerGen --> K8sManifests
    PublicAPIGen --> K8sManifests
    DatabaseGen --> K8sManifests
    WorkspaceGen --> K8sManifests
    ProxyGen --> K8sManifests
    
    K8sManifests --> HelmCharts
```

Sources: [install/installer/go.mod:1-51](), [install/installer/pkg/components/server/configmap.go:27-315](), [install/installer/pkg/components/server/deployment.go:35-473]()

### Configuration System

The installer uses a two-tier configuration system that separates stable, supported configuration from experimental features. This allows for safe evolution of the platform while maintaining backward compatibility.

```mermaid
graph LR
    subgraph "Configuration Layers"
        BaseConfig["Base Config<br/>config.v1.Config"]
        ExpConfig["experimental.Config<br/>Advanced Features"]
    end
    
    subgraph "Configuration Categories"
        WorkspaceConfig["experimental.WorkspaceConfig<br/>Resource Limits, Classes"]
        WebAppConfig["experimental.WebAppConfig<br/>Server Settings, Auth"]
        IDEConfig["experimental.IDEConfig<br/>IDE Proxy, Metrics"]
        Override["experimental.Overrides<br/>Component Overrides"]
    end
    
    BaseConfig --> RenderContext
    ExpConfig --> RenderContext
    
    ExpConfig --> WorkspaceConfig
    ExpConfig --> WebAppConfig
    ExpConfig --> IDEConfig
    ExpConfig --> Override
    
    RenderContext --> ComponentGeneration["Component Generation"]
```

Sources: [install/installer/pkg/config/v1/experimental/experimental.go:25-384]()

## Component Generation Process

Each Gitpod component follows a standardized generation pattern where the installer creates both configuration and deployment resources. The system uses the `RenderContext` to maintain consistent state across all component generators.

### Component Generation Flow

```mermaid
sequenceDiagram
    participant Context as RenderContext
    participant ServerComp as server.Component
    participant ConfigGen as configmap()
    participant DeployGen as deployment()
    participant K8s as Kubernetes API
    
    Context->>ServerComp: Generate server component
    ServerComp->>ConfigGen: Create ConfigMap
    ConfigGen->>ConfigGen: Generate ConfigSerialized
    ConfigGen->>ConfigGen: Marshal to JSON
    ConfigGen->>ServerComp: Return ConfigMap manifest
    
    ServerComp->>DeployGen: Create Deployment
    DeployGen->>DeployGen: Calculate config hash
    DeployGen->>DeployGen: Setup volumes and mounts
    DeployGen->>DeployGen: Configure environment variables
    DeployGen->>ServerComp: Return Deployment manifest
    
    ServerComp->>K8s: Apply manifests
```

Sources: [install/installer/pkg/components/server/configmap.go:27-315](), [install/installer/pkg/components/server/deployment.go:35-473]()

## Core Components and Interfaces

The installer system is built around several key abstractions that enable consistent component generation across all Gitpod services.

### Key Data Structures

| Structure | Purpose | File Reference |
|-----------|---------|----------------|
| `RenderContext` | Central state container for configuration and rendering | [install/installer/pkg/common]() |
| `experimental.Config` | Container for experimental features and overrides | [install/installer/pkg/config/v1/experimental/experimental.go:25-33]() |
| `ConfigSerialized` | Serializable configuration for components | [install/installer/pkg/components/server/types.go:17-66]() |
| `WorkspaceConfig` | Workspace-specific configuration and limits | [install/installer/pkg/config/v1/experimental/experimental.go:50-132]() |

### Component Generator Pattern

Each component implements a consistent interface for generating Kubernetes resources:

```mermaid
graph TB
    subgraph "Component Interface"
        ComponentFunc["func(ctx *RenderContext) ([]runtime.Object, error)"]
    end
    
    subgraph "Standard Generators"
        ConfigMapGen["configmap(ctx) -> ConfigMap"]
        DeploymentGen["deployment(ctx) -> Deployment"]
        ServiceGen["service(ctx) -> Service"]
        SecretGen["secret(ctx) -> Secret"]
    end
    
    subgraph "Generated Resources"
        ConfigMap["corev1.ConfigMap<br/>Application Config"]
        Deployment["appsv1.Deployment<br/>Pod Specification"]
        Service["corev1.Service<br/>Network Exposure"]
        Secret["corev1.Secret<br/>Sensitive Data"]
    end
    
    ComponentFunc --> ConfigMapGen
    ComponentFunc --> DeploymentGen
    ComponentFunc --> ServiceGen
    ComponentFunc --> SecretGen
    
    ConfigMapGen --> ConfigMap
    DeploymentGen --> Deployment
    ServiceGen --> Service
    SecretGen --> Secret
```

Sources: [install/installer/pkg/components/server/configmap.go:27-315](), [install/installer/pkg/components/server/deployment.go:35-473](), [install/installer/pkg/components/public-api-server/configmap.go:30-161]()

## Configuration Management

The installer provides sophisticated configuration management through the experimental configuration system, allowing for feature flags, resource customization, and environment-specific overrides.

### Experimental Configuration Structure

The `experimental.Config` structure provides extensible configuration for advanced features:

- **Workspace Configuration**: Resource limits, CPU/IO limits, workspace classes, and scheduler settings
- **WebApp Configuration**: Server settings, authentication, payment integration, and proxy configuration  
- **IDE Configuration**: IDE proxy settings, metrics collection, and VSX proxy configuration
- **Overrides**: Component-specific overrides using Kubernetes-style selectors

Sources: [install/installer/pkg/config/v1/experimental/experimental.go:25-384]()

### Configuration Processing Flow

```mermaid
graph TD
    subgraph "Configuration Sources"
        UserConfig["User Configuration<br/>config.yaml"]
        DefaultConfig["Default Values<br/>Built-in Defaults"]
        ExpFeatures["Experimental Features<br/>experimental.Config"]
    end
    
    subgraph "Processing Pipeline"
        Validation["Config Validation<br/>Schema Validation"]
        Merging["Config Merging<br/>Precedence Rules"]
        Templating["Template Processing<br/>Variable Substitution"]
    end
    
    subgraph "Component Configuration"
        ServerConfig["Server ConfigSerialized"]
        DatabaseConfig["Database Settings"]
        WorkspaceConfig["Workspace Settings"]
        NetworkConfig["Network Configuration"]
    end
    
    UserConfig --> Validation
    DefaultConfig --> Validation  
    ExpFeatures --> Validation
    
    Validation --> Merging
    Merging --> Templating
    
    Templating --> ServerConfig
    Templating --> DatabaseConfig
    Templating --> WorkspaceConfig
    Templating --> NetworkConfig
```

Sources: [install/installer/pkg/components/server/configmap.go:32-50](), [components/server/src/config.ts:298-432]()

## Deployment Orchestration

The installer coordinates the deployment of all Gitpod components with proper dependency management, configuration distribution, and resource allocation. It ensures that components start in the correct order and have access to required configurations.

### Component Dependencies and Startup

```mermaid
graph TB
    subgraph "Infrastructure Layer"
        Database["Database<br/>MySQL/PostgreSQL"]
        Redis["Redis<br/>Session Store"]
        CertManager["cert-manager<br/>TLS Certificates"]
    end
    
    subgraph "Core Services"
        Server["server<br/>GitpodServerImpl"]
        PublicAPI["public-api-server<br/>External API"]
        ContentService["content-service<br/>Workspace Content"]
        WSManager["ws-manager-mk2<br/>Workspace Controller"]
    end
    
    subgraph "Workspace Runtime"
        WSDaemon["ws-daemon<br/>Node Agent"]
        Supervisor["supervisor<br/>Workspace Runtime"]
        Proxy["ws-proxy<br/>Traffic Routing"]
    end
    
    Database --> Server
    Redis --> Server
    CertManager --> Server
    
    Server --> PublicAPI
    Server --> ContentService
    Server --> WSManager
    
    WSManager --> WSDaemon
    WSDaemon --> Supervisor
    Server --> Proxy
```

Sources: [install/installer/pkg/components/server/deployment.go:351-354](), [install/installer/pkg/components/public-api-server/deployment.go:127-130]()

The installer ensures proper startup ordering through Kubernetes init containers that wait for dependencies to become available before starting dependent services.

Sources: [install/installer/pkg/components/server/deployment.go:35-473](), [install/installer/pkg/components/public-api-server/deployment.go:32-264](), [install/installer/pkg/config/v1/experimental/experimental.go:1-385]()

---

# Page: Development Tooling and Automation

# Development Tooling and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [License.third-party.npm.txt](License.third-party.npm.txt)
- [components/gitpod-protocol/src/ide-frontend-service.ts](components/gitpod-protocol/src/ide-frontend-service.ts)
- [components/ide-proxy/static/image/ide-logo/golandLogo.svg](components/ide-proxy/static/image/ide-logo/golandLogo.svg)
- [components/ide-proxy/static/image/ide-logo/intellijIdeaLogo.svg](components/ide-proxy/static/image/ide-logo/intellijIdeaLogo.svg)
- [components/ide-proxy/static/image/ide-logo/vscode.svg](components/ide-proxy/static/image/ide-logo/vscode.svg)
- [components/ide-proxy/static/image/ide-logo/vscodeInsiders.svg](components/ide-proxy/static/image/ide-logo/vscodeInsiders.svg)
- [dev/changelog/pullrequest.go](dev/changelog/pullrequest.go)
- [dev/changelog/update.go](dev/changelog/update.go)
- [dev/jetbrains-test/gradle/wrapper/gradle-wrapper.jar](dev/jetbrains-test/gradle/wrapper/gradle-wrapper.jar)
- [dev/jetbrains-test/gradle/wrapper/gradle-wrapper.properties](dev/jetbrains-test/gradle/wrapper/gradle-wrapper.properties)
- [dev/jetbrains-test/gradlew.bat](dev/jetbrains-test/gradlew.bat)
- [install/installer/scripts/README.md](install/installer/scripts/README.md)
- [install/installer/scripts/structdoc.go](install/installer/scripts/structdoc.go)

</details>



This document describes the development tooling and automation systems used to maintain the Gitpod codebase. These tools handle changelog generation, documentation automation, and various development workflow tasks that support the project's maintainers and contributors.

## Development Tools Overview

Gitpod's development tooling includes automated systems for changelog management, documentation generation, and project maintenance:

```mermaid
flowchart TD
    A["GitHub Pull Requests"] --> B["Changelog Automation<br>dev/changelog/update.go"]
    B --> C["Changelog Files<br>CHANGELOG.md"]
    
    D["Go Source Code<br>Config Structs"] --> E["Documentation Generator<br>structdoc.go"]
    E --> F["Generated Markdown<br>config.md files"]
    
    G["Development Scripts"] --> H["Project Maintenance<br>Tasks"]
    
    I["CI/CD Pipeline"] --> B
    I --> E
    I --> G
```

The development tooling ecosystem includes:

1. **Changelog Automation**: Automatically generates changelog entries from GitHub PR descriptions
2. **Documentation Generation**: Creates documentation from Go struct definitions using AST parsing
3. **Development Scripts**: Various utilities for project maintenance and development workflows
4. **CI/CD Integration**: Tools that integrate with GitHub Actions and build pipelines

Sources:
- [dev/changelog/update.go]
- [dev/changelog/pullrequest.go]
- [install/installer/scripts/structdoc.go]
- [install/installer/scripts/README.md]

## Changelog Automation System

The changelog automation system automatically generates and maintains changelog entries from GitHub pull request information:

```mermaid
classDiagram
    class "UpdateOptions" {
        Token string
        ChangelogFile string
        Org string
        Repo string
        Branch string
    }
    
    class "ReleaseNote" {
        Breaking bool
        Description string
        URI string
        Num int
        Authors map[string]Author
        MergedAt time.Time
    }
    
    class "Author" {
        Login string
        URL string
    }
    
    class "PullRequestOptions" {
        Title string
        Body string
        Token string
        ApprovalToken string
        Org string
        Repo string
        BaseBranch string
        HeadBranch string
    }
    
    "UpdateOptions" --> "ReleaseNote" : generates
    "ReleaseNote" "1" *-- "*" "Author" : contains
    "PullRequestOptions" --> "github.NewPullRequest" : creates
```

The changelog system consists of several key components:

1. **Changelog Updater (`UpdateOptions`)**: 
   - Parses existing changelog files using `ParseFile` function
   - Fetches new PRs from GitHub API using `GetReleaseNotes`
   - Generates release notes from PR descriptions and metadata

2. **Release Note Structure (`ReleaseNote`)**: 
   - Extracts information from PR bodies looking for `release-note` blocks
   - Tracks breaking changes, descriptions, and author information
   - Maintains PR numbers and merge timestamps for organization

3. **Pull Request Automation (`PullRequestOptions`)**:
   - Creates automated PRs for changelog updates
   - Handles PR approval and labeling workflow
   - Integrates with GitHub's review and merge process

Sources:
- [dev/changelog/update.go:24-31]
- [dev/changelog/update.go:115-127]
- [dev/changelog/pullrequest.go:18-27]

## Changelog Processing Workflow

The changelog automation follows a structured workflow from PR analysis to file generation:

### Changelog Update Process

```mermaid
flowchart LR
    A["Existing CHANGELOG.md"] --> B["ParseFile()"]
    B --> C["lastPrNumber<br>lastPrMonth"]
    C --> D["GetReleaseNotes()"]
    
    E["GitHub API<br>PullRequests.List"] --> D
    D --> F["ReleaseNote[]"]
    F --> G["WriteFile()"]
    G --> H["Updated CHANGELOG.md"]
    
    I["releaseNoteRegexp<br>```release-note```"] --> D
```

The changelog update process operates as follows:
1. **Parse Existing Changelog**: `ParseFile` function scans the existing changelog to find the most recent PR number and date
2. **Fetch New PRs**: `GetReleaseNotes` queries GitHub API for PRs merged after the last processed PR
3. **Extract Release Notes**: Uses regex patterns to find `release-note` blocks in PR descriptions
4. **Generate Output**: `WriteFile` creates updated changelog with new entries sorted by merge date

Sources:
- [dev/changelog/update.go:70-111]
- [dev/changelog/update.go:137-254]
- [dev/changelog/update.go:282-324]

### Pull Request Automation Workflow

```mermaid
flowchart LR
    A["changelog update"] --> B["pullRequestCommand"]
    B --> C["client.PullRequests.Create()"]
    C --> D["Add /assign comment"]
    D --> E["Wait for size/ label"]
    E --> F["Add /approve comment"]
    F --> G["Add lgtm, approved labels"]
    G --> H["approvalClient.CreateReview()"]
```

The PR automation workflow includes:
1. **PR Creation**: Creates a new pull request with changelog updates
2. **Auto-assignment**: Adds `/assign` comment to assign the PR
3. **Label Waiting**: Waits for size classification labels from automated systems
4. **Auto-approval**: Adds approval comments and labels
5. **Review Submission**: Uses a separate token to approve the PR for merging

Sources:
- [dev/changelog/pullrequest.go:35-124]

## Documentation Generation Tools

The documentation generation system automatically creates markdown documentation from Go struct definitions:

### StructDoc Architecture

```mermaid
classDiagram
    class "configDoc" {
        configName string
        doc string
        fields map[string][]fieldSpec
    }
    
    class "fieldSpec" {
        name string
        required bool
        doc string
        value string
        allowedValues string
    }
    
    class "extractTags" {
        tag string
        returns fieldSpec
    }
    
    class "extractPkg" {
        name string
        dir string
        returns configDoc
    }
    
    "configDoc" "1" *-- "*" "fieldSpec" : contains
    "extractTags" --> "fieldSpec" : creates
    "extractPkg" --> "configDoc" : generates
```

The documentation generation includes:
- **AST Parsing**: Uses Go's `go/parser` and `go/ast` packages to analyze source code
- **Struct Tag Extraction**: Parses JSON and validation tags to determine field properties
- **Markdown Generation**: Creates formatted tables with field names, types, and descriptions
- **Multi-version Support**: Handles different versions of configuration structures

Sources:
- [install/installer/scripts/structdoc.go:28-40]
- [install/installer/scripts/structdoc.go:44-75]
- [install/installer/scripts/structdoc.go:77-95]

### Documentation Generation Process

```mermaid
flowchart LR
    A["Go Source Files<br>config/*.go"] --> B["parser.ParseDir()"]
    B --> C["extractStructInfo()"]
    C --> D["extractStructFields()"]
    D --> E["extractTags()"]
    E --> F["fieldSpec objects"]
    F --> G["generateMarkdown()"]
    G --> H["config.md output"]
    
    I["structtag.Parse()"] --> E
    J["JSON tags<br>validate tags"] --> E
```

The documentation generation process:
1. **Parse Source**: `parser.ParseDir` analyzes Go source files in the config directory
2. **Extract Structures**: `extractStructInfo` identifies struct definitions and their documentation
3. **Process Fields**: `extractStructFields` analyzes each field's type, tags, and comments
4. **Parse Tags**: `extractTags` uses the `structtag` library to parse JSON and validation tags
5. **Generate Output**: `generateMarkdown` creates formatted markdown tables with all field information

Sources:
- [install/installer/scripts/structdoc.go:219-236]
- [install/installer/scripts/structdoc.go:97-143]
- [install/installer/scripts/structdoc.go:266-302]

## Release Note Processing

The changelog system includes sophisticated release note extraction and formatting:

### Release Note Extraction

```mermaid
flowchart TD
    A["PR Body Text"] --> B["releaseNoteRegexp<br>(?s)```release-note\\b(.+?)```"]
    B --> C["Extract Note Content"]
    C --> D["Check for 'NONE'"]
    D --> E["Split by Newlines"]
    E --> F["Process Each Line"]
    
    F --> G["Check for '!' prefix"]
    G --> H["Breaking Change<br>breaking = true"]
    G --> I["Regular Change<br>breaking = false"]
    
    H --> J["Create ReleaseNote object"]
    I --> J
    
    K["Legacy Mode<br>Use PR Title"] --> J
```

The release note processing handles:
- **Regex Extraction**: Uses `releaseNoteRegexp` to find release-note blocks in PR descriptions
- **Breaking Change Detection**: Lines starting with `!` are marked as breaking changes
- **Multi-line Support**: Splits release-note blocks into individual entries
- **Legacy Fallback**: Uses PR titles for PRs without release-note blocks
- **Author Attribution**: Collects commit authors for each PR

Sources:
- [dev/changelog/update.go:132]
- [dev/changelog/update.go:211-246]
- [dev/changelog/update.go:256-280]

### Changelog Formatting

| Element | Format | Purpose |
|---------|--------|---------|
| Month Headers | `## January 2023` | Groups entries by merge month |
| Entry Format | `- Description ([#123](url)) - [@author](url)` | Standard changelog entry |
| Breaking Changes | `- *BREAKING* Description ([#123](url))` | Highlights breaking changes |
| Author Links | `[@username](https://github.com/username)` | Credits contributors |

The formatting system:
- **Chronological Organization**: Entries are sorted by merge date in descending order
- **Monthly Grouping**: Changes are grouped under month headers
- **Standardized Format**: Each entry includes description, PR link, and author credits
- **Breaking Change Highlighting**: Breaking changes are marked with `*BREAKING*` prefix

Sources:
- [dev/changelog/update.go:283-324]
- [dev/changelog/update.go:294-312]

## Development Scripts and Utilities

The project includes various development scripts and utilities for maintenance tasks:

### StructDoc Tool Usage

```mermaid
flowchart LR
    A["make config-doc"] --> B["go run ./scripts/structdoc.go"]
    B --> C["--version flag<br>default: v1"]
    C --> D["Parse ./pkg/config/v1/"]
    D --> E["Generate config.md"]
    
    F["./pkg/config/v1/config.go"] --> D
    G["./pkg/config/v1/experimental/"] --> D
```

The StructDoc tool provides:
- **Command-line Interface**: Can be run with `go run ./scripts/structdoc.go --version v1`
- **Version Support**: Supports multiple configuration versions through the `--version` flag
- **Automated Documentation**: Generates comprehensive documentation for configuration structures
- **Make Target Integration**: Available through `make config-doc` for convenience

Usage examples:
```bash
# Generate documentation for v1 config
go run ./scripts/structdoc.go --version "v1"

# Use make target for current version
make config-doc
```

Sources:
- [install/installer/scripts/README.md:14-30]
- [install/installer/scripts/structdoc.go:304-336]

### Integration with CI/CD

| Tool | CI/CD Integration | Purpose |
|------|-------------------|---------|
| Changelog Automation | GitHub Actions workflows | Automated changelog maintenance |
| StructDoc | Build-time documentation | Configuration reference generation |
| Development Scripts | Maintenance tasks | Project health and consistency |

The development tools integrate with CI/CD pipelines to:
- **Automated Changelog Updates**: Triggered by PR merges to maintain up-to-date changelogs
- **Documentation Generation**: Run during build processes to ensure docs stay current
- **Quality Assurance**: Validate code structure and maintain project standards

Sources:
- [dev/changelog/update.go]
- [dev/changelog/pullrequest.go]
- [install/installer/scripts/structdoc.go]

## Configuration Rendering Process

The installer's configuration rendering process:

```mermaid
flowchart LR
    A["experimental.Config"] --> B["configmap() function"]
    B --> C["ConfigSerialized struct"]
    C --> D["JSON marshaling"]
    D --> E["ConfigMap data"]
    
    F["Server Secrets<br>(auth, tokens)"] --> G["Secret objects"]
    
    H["Public API Config"] --> I["public-api-server configmap"]
```

During installation:
1. The installer extracts values from `experimental.Config` 
2. It populates a `ConfigSerialized` structure with all needed settings
3. This structure is marshaled to JSON and stored in a ConfigMap
4. Sensitive values are stored in separate Secret objects
5. Component-specific configurations are created for each service

Sources:
- [install/installer/pkg/components/server/configmap.go:27-315]
- [install/installer/pkg/components/public-api-server/configmap.go:26-184]

## Configuration File Hierarchy

The main configuration files in the system:

| File Path | Purpose | Component |
|-----------|---------|-----------|
| `/config/config.json` | Main server configuration | Server |
| `/gitpod/auth-providers/*` | Auth provider configurations | Server |
| `/stripe-secret/*` | Stripe API credentials | Server, Public API |
| `/secrets/personal-access-token-signing-key` | Token signing keys | Server, Public API |
| `/secrets/auth-pki/*` | Authentication PKI | All components |
| `/config.json` | Public API configuration | Public API Server |

Sources:
- [install/installer/pkg/components/server/deployment.go:155-296]
- [install/installer/pkg/components/public-api-server/deployment.go:40-89]
- [install/installer/pkg/components/server/constants.go:12-40]

## Example Configuration Flow

Let's trace a typical configuration value through the system:

```mermaid
flowchart LR
    A["experimental.Config<br>WebApp.Server.EnableLocalApp"] --> B["configmap() function"]
    B --> C["server-config ConfigMap<br>enableLocalApp: true"]
    C --> D["/config/config.json<br>mounted in pod"]
    D --> E["ConfigFile.fromFile()"]
    E --> F["Config.enableLocalApp"]
    F --> G["Server behavior"]
```

This example shows how the `EnableLocalApp` setting flows from installation definition to runtime behavior:

1. Defined in `experimental.Config.WebApp.Server.EnableLocalApp` 
2. Processed by the `configmap()` function in the installer
3. Stored in the `server-config` ConfigMap as JSON
4. Mounted as a file in the server pod
5. Loaded by `ConfigFile.fromFile()` into the `Config` object
6. Used by the server to determine whether local app functionality is enabled

Sources:
- [install/installer/pkg/components/server/configmap.go:60-66]
- [components/server/src/config.ts:298-320]

## Managing Sensitive Configuration

Sensitive configuration values are handled specially:

```mermaid
flowchart TD
    A["Secrets<br>(stripe, tokens, keys)"] --> B["Kubernetes Secrets"]
    B --> C["Mounted as files"]
    C --> D["Read by components<br>at runtime"]
    
    E["JWT Secrets"] --> B
    F["Signing Keys"] --> B
    G["API Credentials"] --> B
```

Sensitive values are:
1. Stored in Kubernetes Secrets separate from ConfigMaps
2. Mounted as files in the appropriate containers
3. Read at runtime by the components that need them
4. Not exposed via environment variables or logs

Sources:
- [install/installer/pkg/components/server/deployment.go:194-269]
- [install/installer/pkg/components/public-api-server/configmap.go:122-184]

## Extending Configuration

When adding new configuration options:

1. Add fields to the Go `experimental.Config` structure
2. Update the installer's `configmap` function to process the new fields
3. Add corresponding fields to the TypeScript `ConfigSerialized` interface
4. Update the loading logic in `ConfigFile.fromFile` if needed
5. Add any necessary mounting logic for new files

Sources:
- [install/installer/pkg/config/v1/experimental/experimental.go]
- [install/installer/pkg/components/server/configmap.go]
- [components/server/src/config.ts]

## References

- For information about installation options, see [Installer System](#5.3)
- For workspace-specific configuration, see [Workspace Management](#3)

---

# Page: IDE Integration

# IDE Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE.yaml](WORKSPACE.yaml)
- [components/gitpod-protocol/java/gradle.properties](components/gitpod-protocol/java/gradle.properties)
- [components/ide/jetbrains/backend-plugin/BUILD.yaml](components/ide/jetbrains/backend-plugin/BUILD.yaml)
- [components/ide/jetbrains/backend-plugin/build.gradle-latest.kts](components/ide/jetbrains/backend-plugin/build.gradle-latest.kts)
- [components/ide/jetbrains/backend-plugin/build.gradle-stable.kts](components/ide/jetbrains/backend-plugin/build.gradle-stable.kts)
- [components/ide/jetbrains/backend-plugin/build.gradle.kts](components/ide/jetbrains/backend-plugin/build.gradle.kts)
- [components/ide/jetbrains/backend-plugin/build.sh](components/ide/jetbrains/backend-plugin/build.sh)
- [components/ide/jetbrains/backend-plugin/gradle-latest-rider.properties](components/ide/jetbrains/backend-plugin/gradle-latest-rider.properties)
- [components/ide/jetbrains/backend-plugin/gradle-latest.properties](components/ide/jetbrains/backend-plugin/gradle-latest.properties)
- [components/ide/jetbrains/backend-plugin/gradle-stable-rider.properties](components/ide/jetbrains/backend-plugin/gradle-stable-rider.properties)
- [components/ide/jetbrains/backend-plugin/gradle-stable.properties](components/ide/jetbrains/backend-plugin/gradle-stable.properties)
- [components/ide/jetbrains/backend-plugin/gradle.properties](components/ide/jetbrains/backend-plugin/gradle.properties)
- [components/ide/jetbrains/backend-plugin/launch-dev-server.sh](components/ide/jetbrains/backend-plugin/launch-dev-server.sh)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodCLIService.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodCLIService.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodClientProjectSessionTracker.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodClientProjectSessionTracker.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/icons/GitpodIcons.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/icons/GitpodIcons.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/internal/GitpodClientProjectSessionTracker.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/internal/GitpodClientProjectSessionTracker.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/services/HeartbeatService.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/services/HeartbeatService.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/kotlinx/coroutines/guava/ListenableFuture.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/kotlinx/coroutines/guava/ListenableFuture.kt)
- [components/ide/jetbrains/backend-plugin/src/main/resources-latest/META-INF/extensions.xml](components/ide/jetbrains/backend-plugin/src/main/resources-latest/META-INF/extensions.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources-rider/META-INF/plugin.xml](components/ide/jetbrains/backend-plugin/src/main/resources-rider/META-INF/plugin.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources-stable/META-INF/extensions.xml](components/ide/jetbrains/backend-plugin/src/main/resources-stable/META-INF/extensions.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources/META-INF/plugin.xml](components/ide/jetbrains/backend-plugin/src/main/resources/META-INF/plugin.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources/icons/logo.svg](components/ide/jetbrains/backend-plugin/src/main/resources/icons/logo.svg)
- [components/ide/jetbrains/backend-plugin/src/test/kotlin/io/gitpod/jetbrains/remote/util/LocalHostUriTest.kt](components/ide/jetbrains/backend-plugin/src/test/kotlin/io/gitpod/jetbrains/remote/util/LocalHostUriTest.kt)
- [components/ide/jetbrains/launcher/BUILD.yaml](components/ide/jetbrains/launcher/BUILD.yaml)
- [components/ide/jetbrains/launcher/pkg/constant/version.go](components/ide/jetbrains/launcher/pkg/constant/version.go)
- [components/supervisor-api/java/gradle.properties](components/supervisor-api/java/gradle.properties)
- [dev/preview/workflow/preview/patch-ide-configmap.js](dev/preview/workflow/preview/patch-ide-configmap.js)
- [install/installer/pkg/components/ide-service/ide-configmap.json](install/installer/pkg/components/ide-service/ide-configmap.json)
- [install/installer/pkg/components/ide-service/ide_config_configmap.go](install/installer/pkg/components/ide-service/ide_config_configmap.go)
- [install/installer/pkg/components/workspace/ide/constants.go](install/installer/pkg/components/workspace/ide/constants.go)

</details>



This document describes how Gitpod integrates with different Integrated Development Environments (IDEs). It covers the architecture, configuration, and mechanisms that enable various IDEs to work within the Gitpod workspace environment.

## Architecture Overview

The IDE integration in Gitpod follows a modular design that allows for supporting multiple IDE types while maintaining a consistent infrastructure for launching, monitoring, and managing them.

```mermaid
flowchart TB
    subgraph "Workspace Pod"
        Supervisor["Supervisor"]
        WebIDE["Web IDE (VS Code)"]
        DesktopIDE["Desktop IDE (JetBrains)"]
        SSHServer["SSH Server"]
        
        Supervisor --> |"starts & monitors"| WebIDE
        Supervisor --> |"starts & monitors"| DesktopIDE
        Supervisor --> |"manages"| SSHServer
    end
    
    subgraph "External Components"
        IDEConfigMap["IDE Config ConfigMap"]
        IDEImage["IDE Images"]
        ClientIDE["JetBrains Gateway Client"]
        
        IDEConfigMap --> |"configures"| Supervisor
        IDEImage --> |"used by"| Supervisor
        ClientIDE --> |"connects via SSH"| SSHServer
    end
    
    subgraph "Gitpod Services"
        ServerAPI["Gitpod Server API"]
        
        Supervisor <--> |"communicates with"| ServerAPI
    end
```

Sources:
- [components/supervisor/pkg/supervisor/supervisor.go:161-468]()
- [components/supervisor/pkg/supervisor/ssh.go:25-60]()
- [install/installer/pkg/components/ide-service/ide_config_configmap.go:28-123]()

The architecture consists of several key components:

1. **Supervisor**: The central component responsible for starting, monitoring, and controlling the IDE processes.

2. **IDE Configuration**: Stored in ConfigMaps and used by the supervisor to determine available IDEs and their configurations.

3. **IDE Processes**: Different types of IDE processes that run in the workspace:
   - Web IDEs (VS Code in browser)
   - Desktop IDEs (JetBrains products via remote connection)

4. **SSH Server**: Facilitates remote connections to the workspace, particularly important for desktop IDEs.

## IDE Types and Configuration

Gitpod supports various IDE types, with the most prominent being VS Code (web and desktop) and JetBrains IDEs.

```mermaid
classDiagram
    class IDEConfig {
        +String Name
        +String DisplayName
        +String Version
        +String Entrypoint
        +String[] EntrypointArgs
        +int LogRateLimit
        +ReadinessProbe readinessProbe
        +Map~String,String~ Env
    }

    class ReadinessProbe {
        +ReadinessProbeType Type
        +HTTPProbe HTTPProbe
    }

    class IDEOptions {
        +Map~String,IDEOption~ options
        +String DefaultIde
        +String DefaultDesktopIde
    }

    class IDEOption {
        +String orderKey
        +String title
        +String type
        +String logo
        +String image
        +String[] imageLayers
        +boolean allowPin
        +IDEVersion[] versions
    }

    IDEOptions --* IDEOption
    IDEConfig --> ReadinessProbe
```

Sources:
- [components/supervisor/pkg/supervisor/config.go:125-210]()
- [install/installer/pkg/components/ide-service/ide-configmap.json:1-208]()
- [install/installer/pkg/components/workspace/ide/constants.go:7-26]()

### IDE Configuration

IDE configuration is stored in a ConfigMap that defines available IDEs, their versions, and required images. The configuration includes:

| Configuration Field | Description |
|---------------------|-------------|
| `Name` | Unique identifier for the IDE |
| `DisplayName` | Human-readable name |
| `Entrypoint` | Command to start the IDE |
| `EntrypointArgs` | Arguments for the IDE process |
| `LogRateLimit` | Limit for IDE log output |
| `ReadinessProbe` | Configuration for determining IDE readiness |
| `Env` | Environment variables for the IDE process |

Each IDE option in the configuration specifies:

- Available versions
- Container images to use
- IDE-specific settings
- Default IDE selection

Sources:
- [components/supervisor/pkg/supervisor/config.go:125-210]()
- [install/installer/pkg/components/ide-service/ide_config_configmap.go:28-123]()

## IDE Startup and Lifecycle Management

The supervisor is responsible for starting IDE processes and monitoring their lifecycle. This involves:

1. Reading IDE configuration from ConfigMaps
2. Preparing the environment for the IDE
3. Starting the IDE process with appropriate parameters
4. Monitoring IDE readiness
5. Handling IDE process restarts or shutdowns

```mermaid
sequenceDiagram
    participant S as Supervisor
    participant CS as ContentState
    participant IDE as IDE Process
    participant RS as ReadinessState
    
    S->>CS: Wait for content ready
    CS-->>S: Content ready
    S->>S: Prepare IDE launch
    S->>IDE: Launch IDE process
    S->>S: Monitor process
    IDE-->>S: Process started
    
    alt Web IDE
        S->>IDE: Check HTTP endpoint
        IDE-->>S: HTTP response
    else Process probe
        Note over S,IDE: Just check process is running
    end
    
    S->>RS: Set IDE ready state
    
    loop Until shutdown
        S->>IDE: Monitor status
        alt IDE Process Exits
            IDE-->>S: Process exited
            S->>IDE: Restart IDE
        else Shutdown requested
            S->>IDE: Terminate process
        end
    end
```

Sources:
- [components/supervisor/pkg/supervisor/supervisor.go:906-975]()
- [components/supervisor/pkg/supervisor/services.go:51-102]()

### IDE Readiness

Supervisor tracks IDE readiness through readiness probes. Two types are supported:

1. **Process Probe**: Simply checks if the IDE process is running
2. **HTTP Probe**: Makes HTTP requests to a specific endpoint to verify IDE readiness

The readiness state is exposed through the supervisor API and used by the system to determine when the workspace is fully ready for use.

Sources:
- [components/supervisor/pkg/supervisor/services.go:51-102]()
- [components/supervisor/pkg/supervisor/supervisor.go:434-444]()

## IDE-Specific Integrations

### VS Code Integration

VS Code integration is relatively straightforward, with support for both browser-based and desktop versions:

- **Browser VS Code**: Runs directly in the browser and communicates with the workspace
- **Code Desktop**: Desktop version that can connect to the workspace

Configuration for VS Code versions is managed through the IDE ConfigMap, specifying available versions and required container images.

Sources:
- [install/installer/pkg/components/ide-service/ide-configmap.json:4-206]()
- [install/installer/pkg/components/workspace/ide/constants.go:8-14]()

### JetBrains Integration

JetBrains integration is more complex, involving:

1. A backend plugin that runs within the JetBrains IDE in the workspace
2. Integration with the JetBrains Gateway for remote connections
3. Support for multiple JetBrains IDEs (IntelliJ, GoLand, PyCharm, etc.)

```mermaid
flowchart TB
    subgraph "Local Machine"
        Gateway["JetBrains Gateway"]
    end
    
    subgraph "Workspace Pod"
        SSHServer["SSH Server"]
        JBBackendPlugin["JetBrains Backend Plugin"]
        JBLauncher["JetBrains Launcher"]
        SupervisorAPI["Supervisor API"]
        BackendIDE["JetBrains IDE Backend"]
        
        JBBackendPlugin --> |"interfaces with"| SupervisorAPI
        JBLauncher --> |"starts"| BackendIDE
        BackendIDE --> |"loads"| JBBackendPlugin
    end
    
    Gateway --> |"connects via SSH"| SSHServer
    SSHServer --> |"launches"| JBLauncher
```

Sources:
- [components/ide/jetbrains/backend-plugin/src/main/resources/META-INF/plugin.xml:7-150]()
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt:15-69]()
- [install/installer/pkg/components/ide-service/ide-configmap.json:229-361]()

The JetBrains backend plugin provides several features:

1. **Integration with Supervisor API**: Communicates with supervisor for workspace status and management
2. **Port Forwarding**: Manages port forwarding from the workspace to the local machine
3. **Terminal Integration**: Provides terminal access within the IDE
4. **UI Customizations**: Adds Gitpod-specific UI elements to the IDE
5. **Metrics and Monitoring**: Reports IDE usage and performance metrics

Sources:
- [components/ide/jetbrains/backend-plugin/src/main/resources/META-INF/plugin.xml:29-61]()
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt:74-128]()

## Communication Mechanisms

### Supervisor API

The Supervisor provides a gRPC API that allows IDEs to:

1. Get workspace information
2. Report status information
3. Access workspace tokens
4. Control port exposure
5. Manage terminal sessions

```mermaid
flowchart LR
    subgraph "IDE Process"
        JBBackendPlugin["JetBrains Backend Plugin"]
        VSCodeExtension["VS Code Extension"]
    end
    
    subgraph "Supervisor"
        SupervisorAPI["Supervisor gRPC API"]
        StatusService["Status Service"]
        TokenService["Token Service"]
        PortService["Port Service"]
        ControlService["Control Service"]
        InfoService["Info Service"]
    end
    
    JBBackendPlugin --> |"calls"| SupervisorAPI
    VSCodeExtension --> |"calls"| SupervisorAPI
    
    SupervisorAPI --> StatusService
    SupervisorAPI --> TokenService
    SupervisorAPI --> PortService
    SupervisorAPI --> ControlService
    SupervisorAPI --> InfoService
```

Sources:
- [components/supervisor/pkg/supervisor/services.go:35-672]()
- [components/supervisor/pkg/serverapi/publicapi.go:31-462]()

### SSH Integration

For desktop IDEs, especially JetBrains IDEs, SSH integration is crucial:

1. Supervisor starts an SSH server in the workspace
2. Desktop clients connect to the workspace via SSH
3. SSH provides secure authentication and communication

The SSH server is configured to use Gitpod-specific authentication and permissions, allowing for secure remote access to the workspace.

Sources:
- [components/supervisor/pkg/supervisor/ssh.go:25-322]()
- [components/supervisor/pkg/supervisor/supervisor.go:459-468]()
- [components/supervisor/openssh/leeway.Dockerfile:1-70]()

## IDE Selection and Configuration

Users can specify their preferred IDE through:

1. User preferences in the Gitpod dashboard
2. `.gitpod.yml` configuration for repository-specific settings
3. Workspace startup options

The system uses a combination of these inputs to determine which IDE to start and how to configure it.

For JetBrains IDEs, additional configuration includes:

1. Specific IDE type (IntelliJ, GoLand, PyCharm, etc.)
2. IDE version selection
3. IDE-specific plugins and settings

Sources:
- [install/installer/pkg/components/ide-service/ide_config_configmap.go:28-123]()
- [components/supervisor/pkg/supervisor/supervisor.go:183-187]()

## Conclusion

The IDE integration in Gitpod provides a flexible system for supporting various development environments within workspaces. By leveraging the supervisor component and configurable IDE settings, Gitpod accommodates both web-based and desktop IDEs, with particular focus on VS Code and JetBrains products.

The architecture allows for:
- Consistent IDE startup and monitoring
- Flexible IDE selection and configuration
- Remote access via SSH for desktop IDEs
- Seamless communication between IDEs and Gitpod services

This integration enables developers to use their preferred development environments within Gitpod workspaces, enhancing the overall development experience.

---

# Page: IDE Configuration System

# IDE Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE.yaml](WORKSPACE.yaml)
- [components/gitpod-protocol/java/gradle.properties](components/gitpod-protocol/java/gradle.properties)
- [components/ide/jetbrains/backend-plugin/BUILD.yaml](components/ide/jetbrains/backend-plugin/BUILD.yaml)
- [components/ide/jetbrains/backend-plugin/build.gradle-latest.kts](components/ide/jetbrains/backend-plugin/build.gradle-latest.kts)
- [components/ide/jetbrains/backend-plugin/build.gradle-stable.kts](components/ide/jetbrains/backend-plugin/build.gradle-stable.kts)
- [components/ide/jetbrains/backend-plugin/build.gradle.kts](components/ide/jetbrains/backend-plugin/build.gradle.kts)
- [components/ide/jetbrains/backend-plugin/build.sh](components/ide/jetbrains/backend-plugin/build.sh)
- [components/ide/jetbrains/backend-plugin/gradle-latest-rider.properties](components/ide/jetbrains/backend-plugin/gradle-latest-rider.properties)
- [components/ide/jetbrains/backend-plugin/gradle-latest.properties](components/ide/jetbrains/backend-plugin/gradle-latest.properties)
- [components/ide/jetbrains/backend-plugin/gradle-stable-rider.properties](components/ide/jetbrains/backend-plugin/gradle-stable-rider.properties)
- [components/ide/jetbrains/backend-plugin/gradle-stable.properties](components/ide/jetbrains/backend-plugin/gradle-stable.properties)
- [components/ide/jetbrains/backend-plugin/gradle.properties](components/ide/jetbrains/backend-plugin/gradle.properties)
- [components/ide/jetbrains/backend-plugin/launch-dev-server.sh](components/ide/jetbrains/backend-plugin/launch-dev-server.sh)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodCLIService.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodCLIService.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodClientProjectSessionTracker.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodClientProjectSessionTracker.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/icons/GitpodIcons.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/icons/GitpodIcons.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/internal/GitpodClientProjectSessionTracker.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/internal/GitpodClientProjectSessionTracker.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/services/HeartbeatService.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/services/HeartbeatService.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/kotlinx/coroutines/guava/ListenableFuture.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/kotlinx/coroutines/guava/ListenableFuture.kt)
- [components/ide/jetbrains/backend-plugin/src/main/resources-latest/META-INF/extensions.xml](components/ide/jetbrains/backend-plugin/src/main/resources-latest/META-INF/extensions.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources-rider/META-INF/plugin.xml](components/ide/jetbrains/backend-plugin/src/main/resources-rider/META-INF/plugin.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources-stable/META-INF/extensions.xml](components/ide/jetbrains/backend-plugin/src/main/resources-stable/META-INF/extensions.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources/META-INF/plugin.xml](components/ide/jetbrains/backend-plugin/src/main/resources/META-INF/plugin.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources/icons/logo.svg](components/ide/jetbrains/backend-plugin/src/main/resources/icons/logo.svg)
- [components/ide/jetbrains/backend-plugin/src/test/kotlin/io/gitpod/jetbrains/remote/util/LocalHostUriTest.kt](components/ide/jetbrains/backend-plugin/src/test/kotlin/io/gitpod/jetbrains/remote/util/LocalHostUriTest.kt)
- [components/ide/jetbrains/launcher/BUILD.yaml](components/ide/jetbrains/launcher/BUILD.yaml)
- [components/ide/jetbrains/launcher/pkg/constant/version.go](components/ide/jetbrains/launcher/pkg/constant/version.go)
- [components/supervisor-api/java/gradle.properties](components/supervisor-api/java/gradle.properties)
- [dev/preview/workflow/preview/patch-ide-configmap.js](dev/preview/workflow/preview/patch-ide-configmap.js)
- [install/installer/pkg/components/ide-service/ide-configmap.json](install/installer/pkg/components/ide-service/ide-configmap.json)
- [install/installer/pkg/components/ide-service/ide_config_configmap.go](install/installer/pkg/components/ide-service/ide_config_configmap.go)
- [install/installer/pkg/components/workspace/ide/constants.go](install/installer/pkg/components/workspace/ide/constants.go)

</details>



## Purpose and Scope

The IDE Configuration System manages the configuration and deployment of supported Integrated Development Environments (IDEs) within Gitpod workspaces. This system defines which IDEs are available to users, their versions, associated container images, and deployment metadata. The configuration is generated at build time and deployed as Kubernetes ConfigMaps that workspace components consume to provision IDE environments.

For information about JetBrains IDE backend integration and plugin system, see [JetBrains Integration](#6.2). For VS Code-specific integration details, see [VS Code Integration](#6.3).

## Configuration Architecture

The IDE Configuration System follows a template-based approach where build-time arguments are processed through Go templates to generate runtime configuration deployed as Kubernetes ConfigMaps.

### Configuration Flow

```mermaid
graph TD
    workspace_yaml["WORKSPACE.yaml<br/>Build Arguments"] --> installer["Installer System<br/>GenerateIDEConfigmap()"]
    constants_go["constants.go<br/>IDE Image Names"] --> installer
    ide_template["ide-configmap.json<br/>Configuration Template"] --> installer
    installer --> configmap["ide-config ConfigMap<br/>Kubernetes Resource"]
    configmap --> supervisor["Supervisor<br/>Workspace Runtime"]
    configmap --> dashboard["Dashboard<br/>IDE Selection UI"]
    configmap --> ws_manager["Workspace Manager<br/>IDE Provisioning"]
```

Sources: [WORKSPACE.yaml:1-66](), [install/installer/pkg/components/ide-service/ide_config_configmap.go:28-123](), [install/installer/pkg/components/ide-service/ide-configmap.json:1-50]()

### Core Components

The system consists of several interconnected components that manage IDE configuration from build time to runtime:

```mermaid
graph TB
    subgraph "Build Time"
        workspace_args["WORKSPACE.yaml<br/>Download URLs & Versions"]
        ide_constants["ide/constants.go<br/>Image Name Constants"]
        template_file["ide-configmap.json<br/>JSON Template"]
    end
    
    subgraph "Generation Process"
        generator["GenerateIDEConfigmap()<br/>Template Processing"]
        configtemplate["ConfigTemplate Struct<br/>Template Variables"]
    end
    
    subgraph "Runtime Deployment"
        configmap_k8s["ide-config ConfigMap<br/>Kubernetes Resource"]
        ide_service["IDE Service<br/>ConfigMap Consumer"]
    end
    
    workspace_args --> configtemplate
    ide_constants --> configtemplate
    template_file --> generator
    configtemplate --> generator
    generator --> configmap_k8s
    configmap_k8s --> ide_service
```

Sources: [install/installer/pkg/components/ide-service/ide_config_configmap.go:52-96](), [install/installer/pkg/components/workspace/ide/constants.go:7-26]()

## Build Arguments and Version Management

The system sources IDE versions and download URLs from `WORKSPACE.yaml`, which serves as the central configuration for all IDE binaries and their versions.

### IDE Version Configuration

| IDE | URL Variable | Current Version |
|-----|-------------|-----------------|
| IntelliJ IDEA | `intellijDownloadUrl` | 2025.1.1.1 |
| GoLand | `golandDownloadUrl` | 2025.1.1 |
| PyCharm | `pycharmDownloadUrl` | 2025.1.1.1 |
| PhpStorm | `phpstormDownloadUrl` | 2025.1.1 |
| WebStorm | `webstormDownloadUrl` | 2025.1.1 |
| RubyMine | `rubymineDownloadUrl` | 2025.1.1 |
| Rider | `riderDownloadUrl` | 2024.1.4 |
| CLion | `clionDownloadUrl` | 2025.1.1 |
| RustRover | `rustroverDownloadUrl` | 2025.1.2 |

The system also maintains version information for supporting components:

- `jbBackendVersion`: Backend plugin version for JetBrains IDEs
- `codeCommit`: VS Code commit hash for image versioning
- `codeVersion`: VS Code version (currently 1.102.3)

Sources: [WORKSPACE.yaml:16-25](), [WORKSPACE.yaml:10-12]()

## Container Image Management

Each IDE configuration includes container image references that are templated and resolved during ConfigMap generation. The system supports both stable and latest image variants.

### Image Naming Convention

```mermaid
graph LR
    repository["Repository Base<br/>{{.Repository}}"] --> ide_type["IDE Type<br/>/ide/code, /ide/intellij"]
    ide_type --> commit_tag["Commit Tag<br/>:commit-{hash}"]
    commit_tag --> variant["Variant Suffix<br/>-latest, -rider"]
    
    subgraph "Example Images"
        code_img["eu.gcr.io/gitpod-dev/ide/code:commit-abc123"]
        intellij_img["eu.gcr.io/gitpod-dev/ide/intellij:commit-def456"]
        plugin_img["eu.gcr.io/gitpod-dev/ide/jb-backend-plugin:commit-ghi789"]
    end
```

Sources: [install/installer/pkg/components/workspace/ide/constants.go:8-26](), [install/installer/pkg/components/ide-service/ide-configmap.json:11-19]()

### Image Layer Architecture

JetBrains IDEs use a layered image approach where the main IDE image is composed of multiple layers:

- **Base IDE Image**: The core IntelliJ platform installation
- **Backend Plugin Layer**: Gitpod-specific integration plugin
- **Launcher Layer**: JetBrains launcher component for remote development

```mermaid
graph TD
    ide_image["IDE Image<br/>intellij:commit-xyz"] --> plugin_layer["Plugin Layer<br/>jb-backend-plugin:commit-xyz"]
    ide_image --> launcher_layer["Launcher Layer<br/>jb-launcher:commit-xyz"]
    plugin_layer --> gitpod_integration["Gitpod Integration<br/>Remote Development Features"]
    launcher_layer --> remote_dev["Remote Development<br/>Gateway Support"]
```

Sources: [install/installer/pkg/components/ide-service/ide-configmap.json:279-286](), [install/installer/pkg/components/ide-service/ide_config_configmap.go:78-82]()

## ConfigMap Generation Process

The `GenerateIDEConfigmap` function processes the JSON template with build-time variables to produce the final IDE configuration.

### Template Processing

```mermaid
graph TB
    subgraph "Input Sources"
        render_ctx["RenderContext<br/>Build Configuration"]
        version_manifest["VersionManifest<br/>Component Versions"] 
        config_template["ConfigTemplate<br/>Template Variables"]
    end
    
    subgraph "Processing Steps"
        template_parse["template.Parse()<br/>Load JSON Template"]
        template_exec["template.Execute()<br/>Variable Substitution"]
        json_unmarshal["json.Unmarshal()<br/>Parse Final JSON"]
        validation["Validation<br/>IDE Type Checks"]
    end
    
    subgraph "Output"
        ide_config["IDEConfig Struct<br/>Structured Configuration"]
        configmap_obj["ConfigMap Object<br/>Kubernetes Resource"]
    end
    
    render_ctx --> config_template
    version_manifest --> config_template
    config_template --> template_exec
    template_parse --> template_exec
    template_exec --> json_unmarshal
    json_unmarshal --> validation
    validation --> ide_config
    ide_config --> configmap_obj
```

Sources: [install/installer/pkg/components/ide-service/ide_config_configmap.go:98-122](), [install/installer/pkg/components/ide-service/ide_config_configmap.go:125-149]()

### Configuration Validation

The system performs validation to ensure IDE configuration integrity:

- **Default IDE Check**: Ensures the default IDE points to a browser-type IDE option
- **Desktop IDE Check**: Validates the default desktop IDE points to a desktop-type IDE option
- **Image Resolution**: Verifies all image references can be resolved

Sources: [install/installer/pkg/components/ide-service/ide_config_configmap.go:115-121]()

## Supported IDE Configuration Structure

The configuration defines IDE options with metadata for user selection and workspace provisioning.

### IDE Option Schema

Each IDE in the configuration includes:

```json
{
  "orderKey": "ordering_priority",
  "title": "Display Name",
  "type": "browser|desktop", 
  "logo": "logo_url",
  "label": "version_label",
  "image": "container_image",
  "latestImage": "latest_container_image",
  "allowPin": true|false,
  "versions": [...]
}
```

### Browser vs Desktop IDEs

**Browser IDEs** (type: `browser`):
- VS Code: Web-based IDE running in browser
- Code 1.85: Legacy VS Code version support

**Desktop IDEs** (type: `desktop`):
- IntelliJ IDEA Ultimate
- GoLand, PyCharm Professional, PhpStorm
- WebStorm, RubyMine, Rider, CLion, RustRover

Sources: [install/installer/pkg/components/ide-service/ide-configmap.json:4-11](), [install/installer/pkg/components/ide-service/ide-configmap.json:269-276]()

### Version Pinning Support

IDEs with `"allowPin": true` support version pinning, allowing users to select specific IDE versions rather than always using the latest. This includes:

- VS Code (with extensive version history)
- All JetBrains IDEs (IntelliJ, GoLand, PyCharm, etc.)

Each pinnable IDE maintains a `versions` array with historical releases and their corresponding container images.

Sources: [install/installer/pkg/components/ide-service/ide-configmap.json:21-247](), [install/installer/pkg/components/ide-service/ide-configmap.json:287-417]()

## JetBrains Backend Plugin Integration

The configuration system includes specific support for JetBrains IDEs through the backend plugin system, which enables remote development capabilities.

### Plugin Configuration Structure

```mermaid
graph TD
    subgraph "JetBrains Plugin System"
        plugin_config["gradle.properties<br/>Plugin Configuration"]
        build_variants["Build Variants<br/>stable, latest, rider"]
        platform_config["Platform Properties<br/>IDE Version Compatibility"]
    end
    
    subgraph "Generated Artifacts"
        plugin_stable["jb-backend-plugin<br/>Stable Version"]
        plugin_latest["jb-backend-plugin<br/>Latest Version"] 
        plugin_rider["jb-backend-plugin<br/>Rider Variant"]
    end
    
    subgraph "Integration Points"
        ide_configmap["IDE ConfigMap<br/>Plugin Image References"]
        workspace_runtime["Workspace Runtime<br/>Plugin Loading"]
    end
    
    plugin_config --> build_variants
    build_variants --> plugin_stable
    build_variants --> plugin_latest
    build_variants --> plugin_rider
    plugin_stable --> ide_configmap
    plugin_latest --> ide_configmap
    plugin_rider --> ide_configmap
    ide_configmap --> workspace_runtime
```

Sources: [components/ide/jetbrains/backend-plugin/gradle.properties:1-27](), [components/ide/jetbrains/backend-plugin/BUILD.yaml:9-64]()

### Platform Version Management

The JetBrains plugin system maintains compatibility matrices through properties files:

- `gradle-stable.properties`: Stable IDE platform versions
- `gradle-latest.properties`: Latest/preview IDE platform versions  
- `gradle-stable-rider.properties`: Rider-specific stable versions
- `gradle-latest-rider.properties`: Rider-specific latest versions

Each properties file defines:
- `pluginSinceBuild`/`pluginUntilBuild`: IDE version compatibility range
- `platformVersion`: Target IDE platform version
- `pluginVerifierIdeVersions`: Versions for plugin verification

Sources: [components/ide/jetbrains/backend-plugin/gradle-stable.properties:5-11](), [components/ide/jetbrains/backend-plugin/gradle-latest.properties:5-11]()

---

# Page: JetBrains Integration

# JetBrains Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE.yaml](WORKSPACE.yaml)
- [components/gitpod-protocol/java/gradle.properties](components/gitpod-protocol/java/gradle.properties)
- [components/ide/jetbrains/backend-plugin/BUILD.yaml](components/ide/jetbrains/backend-plugin/BUILD.yaml)
- [components/ide/jetbrains/backend-plugin/build.gradle-latest.kts](components/ide/jetbrains/backend-plugin/build.gradle-latest.kts)
- [components/ide/jetbrains/backend-plugin/build.gradle-stable.kts](components/ide/jetbrains/backend-plugin/build.gradle-stable.kts)
- [components/ide/jetbrains/backend-plugin/build.gradle.kts](components/ide/jetbrains/backend-plugin/build.gradle.kts)
- [components/ide/jetbrains/backend-plugin/build.sh](components/ide/jetbrains/backend-plugin/build.sh)
- [components/ide/jetbrains/backend-plugin/gradle-latest-rider.properties](components/ide/jetbrains/backend-plugin/gradle-latest-rider.properties)
- [components/ide/jetbrains/backend-plugin/gradle-latest.properties](components/ide/jetbrains/backend-plugin/gradle-latest.properties)
- [components/ide/jetbrains/backend-plugin/gradle-stable-rider.properties](components/ide/jetbrains/backend-plugin/gradle-stable-rider.properties)
- [components/ide/jetbrains/backend-plugin/gradle-stable.properties](components/ide/jetbrains/backend-plugin/gradle-stable.properties)
- [components/ide/jetbrains/backend-plugin/gradle.properties](components/ide/jetbrains/backend-plugin/gradle.properties)
- [components/ide/jetbrains/backend-plugin/launch-dev-server.sh](components/ide/jetbrains/backend-plugin/launch-dev-server.sh)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodCLIService.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodCLIService.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodClientProjectSessionTracker.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodClientProjectSessionTracker.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/icons/GitpodIcons.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/icons/GitpodIcons.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/internal/GitpodClientProjectSessionTracker.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/internal/GitpodClientProjectSessionTracker.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/services/HeartbeatService.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/services/HeartbeatService.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/kotlinx/coroutines/guava/ListenableFuture.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/kotlinx/coroutines/guava/ListenableFuture.kt)
- [components/ide/jetbrains/backend-plugin/src/main/resources-latest/META-INF/extensions.xml](components/ide/jetbrains/backend-plugin/src/main/resources-latest/META-INF/extensions.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources-rider/META-INF/plugin.xml](components/ide/jetbrains/backend-plugin/src/main/resources-rider/META-INF/plugin.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources-stable/META-INF/extensions.xml](components/ide/jetbrains/backend-plugin/src/main/resources-stable/META-INF/extensions.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources/META-INF/plugin.xml](components/ide/jetbrains/backend-plugin/src/main/resources/META-INF/plugin.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources/icons/logo.svg](components/ide/jetbrains/backend-plugin/src/main/resources/icons/logo.svg)
- [components/ide/jetbrains/backend-plugin/src/test/kotlin/io/gitpod/jetbrains/remote/util/LocalHostUriTest.kt](components/ide/jetbrains/backend-plugin/src/test/kotlin/io/gitpod/jetbrains/remote/util/LocalHostUriTest.kt)
- [components/ide/jetbrains/launcher/BUILD.yaml](components/ide/jetbrains/launcher/BUILD.yaml)
- [components/ide/jetbrains/launcher/pkg/constant/version.go](components/ide/jetbrains/launcher/pkg/constant/version.go)
- [components/supervisor-api/java/gradle.properties](components/supervisor-api/java/gradle.properties)
- [dev/preview/workflow/preview/patch-ide-configmap.js](dev/preview/workflow/preview/patch-ide-configmap.js)
- [install/installer/pkg/components/ide-service/ide-configmap.json](install/installer/pkg/components/ide-service/ide-configmap.json)
- [install/installer/pkg/components/ide-service/ide_config_configmap.go](install/installer/pkg/components/ide-service/ide_config_configmap.go)
- [install/installer/pkg/components/workspace/ide/constants.go](install/installer/pkg/components/workspace/ide/constants.go)

</details>



This page documents the integration between Gitpod and JetBrains IDEs, explaining how Gitpod enables remote development with various JetBrains products. For information about IDE configuration in general, see [IDE Configuration](#6.1).

## Overview

Gitpod provides integration with JetBrains IDEs through a specialized backend plugin and launcher system. This allows users to connect to a Gitpod workspace using JetBrains Gateway from their local machine while the JetBrains backend runs directly in the Gitpod workspace.

The integration supports multiple JetBrains products including:
- IntelliJ IDEA Ultimate
- GoLand
- PyCharm Professional
- PhpStorm
- RubyMine
- WebStorm
- Rider
- CLion
- RustRover

```mermaid
flowchart TB
    subgraph "User's Local Machine"
        GatewayClient["JetBrains Gateway"]
    end

    subgraph "Gitpod Workspace"
        JBBackend["JetBrains Backend"]
        BackendPlugin["Gitpod Backend Plugin"]
        Supervisor["Gitpod Supervisor"]
        GitpodServer["Gitpod Server"]
    end

    GatewayClient -- "Remote Connection" --> JBBackend
    JBBackend <--> BackendPlugin
    BackendPlugin <--> Supervisor
    BackendPlugin <--> GitpodServer
```

Sources:
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt]()
- [test/tests/ide/jetbrains/gateway_test.go]()

## Architecture

The JetBrains integration architecture consists of several key components:

```mermaid
flowchart TB
    subgraph "JetBrains Backend Plugin"
        GitpodManager["GitpodManager"]
        HeartbeatService["HeartbeatService"]
        PortForwardingSvc["GitpodPortForwardingService"]
        ProjectSessionTracker["GitpodClientProjectSessionTracker"]
        CLIService["GitpodCLIService"]
        MetricProvider["GitpodMetricProvider"]
    end

    subgraph "Gitpod Infrastructure"
        Supervisor["Supervisor API"]
        GitpodProtocol["Gitpod Protocol"]
    end

    subgraph "IDE Components"
        JBPlugins["JetBrains IDE Plugins"]
        JBActions["IDE Actions"]
    end

    GitpodManager <--> Supervisor
    GitpodManager <--> GitpodProtocol
    HeartbeatService --> GitpodManager
    PortForwardingSvc --> GitpodManager
    ProjectSessionTracker --> GitpodManager
    CLIService --> GitpodManager
    MetricProvider --> GitpodManager
    GitpodManager --> JBActions
    JBPlugins --> GitpodManager
```

Sources:
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt]()
- [components/ide/jetbrains/backend-plugin/src/main/resources/META-INF/plugin.xml]()

### Plugin Variants

The backend plugin is built in several variants to support different JetBrains IDE versions:

1. **Stable**: Compatible with stable JetBrains IDE releases
2. **Latest**: Compatible with EAP (Early Access Program) JetBrains IDE releases
3. **Rider Variants**: Special variants for JetBrains Rider (both stable and latest)

Each variant is built with specific build numbers and compatibility ranges defined in its properties files.

Sources:
- [components/ide/jetbrains/backend-plugin/BUILD.yaml]()
- [components/ide/jetbrains/backend-plugin/gradle-stable.properties]()
- [components/ide/jetbrains/backend-plugin/gradle-latest.properties]()
- [components/ide/jetbrains/backend-plugin/gradle-stable-rider.properties]()
- [components/ide/jetbrains/backend-plugin/gradle-latest-rider.properties]()

## Core Components

### GitpodManager

`GitpodManager` is the central service in the backend plugin that coordinates communication between the JetBrains IDE and Gitpod infrastructure. It:

1. Establishes connections to the Supervisor API and Gitpod Server
2. Collects and reports metrics
3. Handles workspace information
4. Manages workspaces status and activity tracking

Key functionality:
- Retrieves workspace information from Supervisor
- Connects to Gitpod server using authentication tokens
- Tracks IDE events with detailed properties
- Monitors system resources and reports metrics

Sources:
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt]()

### HeartbeatService

The `HeartbeatService` sends periodic activity signals to keep the workspace active and report IDE status:

- Checks controller status to determine if the IDE client is connected
- Sends heartbeats to Gitpod server to prevent workspace timeouts
- Reports when the IDE is closed to properly handle workspace activity tracking

Sources:
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/services/HeartbeatService.kt]()

### Port Forwarding

The JetBrains integration provides advanced port forwarding functionality:

- Detects exposed ports in the workspace
- Shows notifications for newly exposed services
- Provides options to make ports public or private
- Integrates with IDE tooling for convenient access to exposed services

```mermaid
sequenceDiagram
    participant Workspace as "Workspace Process"
    participant Supervisor as "Gitpod Supervisor"
    participant Plugin as "JetBrains Backend Plugin"
    participant IDE as "JetBrains IDE UI"
    participant Browser as "Web Browser"
    
    Workspace->>Supervisor: Open port
    Supervisor->>Plugin: Port status update
    Plugin->>Plugin: Check port configuration
    
    alt Automatic browser open
        Plugin->>Browser: Open URL for port
    else Notification required
        Plugin->>IDE: Show port notification
        IDE->>Plugin: User clicks "Open Browser"
        Plugin->>Browser: Open URL for port
    else Make public
        IDE->>Plugin: User clicks "Make Public"
        Plugin->>Supervisor: Change port visibility
    end
```

Sources:
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodClientProjectSessionTracker.kt]()
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodPortForwardingServiceImpl.kt]()

## IDE Configuration

The JetBrains integration is configured through a templated system that generates the IDE configuration ConfigMap. The configuration is built from a JSON template processed by the `GenerateIDEConfigmap` function in the installer.

### Template System

The IDE configuration uses Go templates with variables populated from the build system:

```mermaid
flowchart LR
    subgraph "Build System"
        WorkspaceYAML["WORKSPACE.yaml"]
        VersionManifest["Version Manifest"]
    end
    
    subgraph "Template Processing"
        ConfigTemplate["ConfigTemplate struct"]
        GoTemplate["ide-configmap.json template"]
        GenerateFunc["GenerateIDEConfigmap()"]
    end
    
    subgraph "Runtime Configuration"
        IDEConfigMap["ide-config ConfigMap"]
        GitpodServer["GitpodServerImpl"]
    end
    
    WorkspaceYAML --> ConfigTemplate
    VersionManifest --> ConfigTemplate
    ConfigTemplate --> GoTemplate
    GoTemplate --> GenerateFunc
    GenerateFunc --> IDEConfigMap
    IDEConfigMap --> GitpodServer
```

Key template variables include:
- `{{.Repository}}`: Container registry base URL  
- `{{.JetBrainsPluginImage}}`: Backend plugin image reference
- `{{.JetBrainsLauncherImage}}`: Launcher image reference
- `{{.ResolvedJBImageLatest.IntelliJ}}`: Latest IntelliJ image
- `{{.IdeLogoBase}}`: Base URL for IDE logos

### Configuration Structure

```mermaid
classDiagram
    class IDEConfig {
        supervisorImage: string
        ideOptions: IDEOptions
    }
    
    class IDEOptions {
        options: Map~string, IDEOption~
        defaultIde: string
        defaultDesktopIde: string
    }
    
    class IDEOption {
        orderKey: string
        title: string
        type: string
        logo: string
        image: string
        latestImage: string
        pluginImage: string
        pluginLatestImage: string
        imageLayers: string[]
        latestImageLayers: string[]
        allowPin: boolean
        versions: IDEVersion[]
    }
    
    class IDEVersion {
        version: string
        image: string
        imageLayers: string[]
    }
    
    IDEConfig --> IDEOptions
    IDEOptions --> "many" IDEOption
    IDEOption --> "many" IDEVersion
```

Each JetBrains IDE entry contains:
- **Image layers**: Backend plugin (`jb-backend-plugin`) and launcher (`jb-launcher`) 
- **Version history**: Multiple versions with pinned commits
- **Latest resolution**: Dynamic latest image resolution based on `ResolveLatest` setting

### Version Management

IDE versions are managed through multiple sources:

1. **WORKSPACE.yaml**: Defines build arguments for IDE downloads
2. **Version Manifest**: Contains commit references for image builds  
3. **IDE ConfigMap**: Maps versions to specific container images

The `resolveLatestImage` function determines whether to use dynamic latest tags or pinned versions based on the `IDE.ResolveLatest` configuration setting.

Sources:
- [install/installer/pkg/components/ide-service/ide-configmap.json:1-50]()
- [install/installer/pkg/components/ide-service/ide_config_configmap.go:28-123]()
- [install/installer/pkg/components/workspace/ide/constants.go:7-26]()
- [WORKSPACE.yaml:16-25]()

## JetBrains Backend Plugin Internals

The backend plugin is a JetBrains plugin written in Kotlin that integrates with the remote development capabilities of JetBrains IDEs.

### Key Plugin Components

1. **Plugin Registration**: Registered in the JetBrains platform with specific dependencies and extensions

2. **Actions**: Custom actions added to the IDE UI:
   - Stop Workspace
   - Open Dashboard
   - Extend Workspace Timeout
   - Open Context
   - Open Settings
   - Share Workspace Snapshot
   - Open Access Control
   - Documentation
   - Upgrade Subscription
   - Community Chat
   - Report Issue
   - Social media links
   - Port URL copying actions

3. **Services**:
   - `GitpodManager`: Central management service
   - `HeartbeatService`: Activity tracking
   - `GitpodTerminalService`: Terminal integration
   - `GitpodPortForwardingService`: Port handling
   - `GitpodIgnoredPortsForNotificationService`: Port notification configuration

4. **Metric Monitoring**:
   - Resource usage tracking (CPU, memory)
   - Workspace class information
   - Performance metrics visualization
   - Metric reporting to Prometheus

5. **Client Session Tracking**:
   - Different implementations for stable vs. latest platforms
   - Language usage analytics
   - Port notification management

Sources:
- [components/ide/jetbrains/backend-plugin/src/main/resources/META-INF/plugin.xml]()
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt]()
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodMetricProvider.kt]()
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/AbstractGitpodMetricControlProvider.kt]()

## Connection Flow

The connection between a user's local machine and a Gitpod workspace with JetBrains IDE follows this flow:

```mermaid
sequenceDiagram
    participant User
    participant Gateway as "JetBrains Gateway"
    participant Gitpod as "Gitpod Dashboard"
    participant Workspace as "Gitpod Workspace"
    participant Supervisor
    participant JB as "JetBrains Backend"
    
    User->>Gitpod: Start workspace with JetBrains IDE
    Gitpod->>Workspace: Initialize workspace
    Workspace->>Supervisor: Start services
    Workspace->>JB: Start JetBrains backend server
    Workspace->>JB: Load Gitpod backend plugin
    JB->>Supervisor: Connect and retrieve workspace info
    
    User->>Gateway: Open JetBrains Gateway
    User->>Gateway: Connect to Gitpod workspace
    Gateway->>JB: Establish remote connection
    
    JB->>Supervisor: Start monitoring ports
    JB->>Supervisor: Send heartbeats
    
    Note over Gateway, JB: User works in connected IDE session
```

Sources:
- [test/tests/ide/jetbrains/gateway_test.go]()
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt]()

## Supported JetBrains IDEs

The Gitpod JetBrains integration supports a comprehensive range of IDEs with version-specific configurations and layered container architecture.

### IDE Configuration Matrix

| IDE | Description | Order Key | Current Version | Image Constant |
|-----|-------------|-----------|----------------|----------------|
| IntelliJ IDEA | Ultimate Edition | 040 | 2025.1 | `IntelliJDesktopIDEImage` |
| GoLand | Go Development | 050 | 2025.1 | `GoLandDesktopIdeImage` |
| PyCharm | Python Professional | 060 | 2025.1 | `PyCharmDesktopIdeImage` |
| PhpStorm | PHP Development | 070 | 2025.1 | `PhpStormDesktopIdeImage` |
| RubyMine | Ruby Development | 080 | 2025.1 | `RubyMineDesktopIdeImage` |
| WebStorm | JavaScript/TypeScript | 090 | 2025.1 | `WebStormDesktopIdeImage` |
| Rider | .NET Development | 100 | 2024.1.4 | `RiderDesktopIdeImage` |
| CLion | C/C++ Development | 110 | 2025.1 | `CLionDesktopIdeImage` |
| RustRover | Rust Development | 120 | 2025.1.2 | `RustRoverDesktopIdeImage` |

### Container Image Architecture

Each JetBrains IDE uses a layered container architecture:

```mermaid
flowchart TB
    subgraph "IDE Container Layers"
        BaseIDE["Base JetBrains IDE<br/>(e.g., ide/intellij:commit-*)"]
        BackendPlugin["JetBrains Backend Plugin<br/>(ide/jb-backend-plugin:commit-*)"]
        Launcher["JetBrains Launcher<br/>(ide/jb-launcher:commit-*)"]
    end
    
    subgraph "Runtime Components"
        Supervisor["Gitpod Supervisor"]
        WorkspaceContent["Workspace Content"]
    end
    
    BaseIDE --> BackendPlugin
    BaseIDE --> Launcher
    BackendPlugin --> Supervisor
    Launcher --> WorkspaceContent
```

### Version Management and Pinning

The system supports multiple approaches to version management:

1. **Latest Resolution**: Dynamic resolution to newest compatible versions
2. **Version Pinning**: Users can pin specific IDE versions via `allowPin: true`
3. **Version History**: Each IDE maintains a history of supported versions

Example version configuration for IntelliJ IDEA:
- **Latest**: `2025.1` (dynamic resolution)
- **Pinned Options**: `2024.3.3`, `2024.3.2`, `2024.3.1.1`, etc.
- **Image Layers**: Backend plugin + launcher for each version

### Download URLs and Build Integration

IDE downloads are configured in `WORKSPACE.yaml` with specific version URLs:

```yaml
intellijDownloadUrl: "https://download.jetbrains.com/idea/ideaIU-2025.1.1.1.tar.gz"
golandDownloadUrl: "https://download.jetbrains.com/go/goland-2025.1.1.tar.gz"
pycharmDownloadUrl: "https://download.jetbrains.com/python/pycharm-2025.1.1.1.tar.gz"
phpstormDownloadUrl: "https://download.jetbrains.com/webide/PhpStorm-2025.1.1.tar.gz"
riderDownloadUrl: "https://download.jetbrains.com/rider/JetBrains.Rider-2024.1.4.tar.gz"
```

### Plugin Compatibility

All IDEs integrate with shared components:

| Component | Purpose | Image Reference |
|-----------|---------|-----------------|
| Backend Plugin | Gitpod integration logic | `JetBrainsBackendPluginImage` |
| Plugin (Latest) | EAP compatibility | `JetBrainsBackendPluginLatestImage` |
| Launcher | Connection management | `JetBrainsLauncherImage` |

Sources:
- [install/installer/pkg/components/ide-service/ide-configmap.json:269-791]()
- [install/installer/pkg/components/workspace/ide/constants.go:15-26]()
- [WORKSPACE.yaml:16-25]()
- [install/installer/pkg/components/ide-service/ide_config_configmap.go:83-93]()

## Integration Testing

The JetBrains integration is tested through automated tests that verify:

1. **Gateway Connection**: Tests that all supported JetBrains IDEs can connect via Gateway
2. **Project Opening**: Tests opening both preconfigured and non-preconfigured repositories
3. **Warmup Indexing**: Tests that the indexing warmup feature correctly prepares projects

The tests use Gitpod's testing framework to start workspaces with different JetBrains IDEs, connect to them, and verify functionality.

For warmup indexing, the tests specifically:
1. Create a repository and trigger a prebuild
2. Wait for the prebuild to complete
3. Start a workspace using the prebuild
4. Verify the presence of warmup.log
5. Check that indexing has been performed correctly

Sources:
- [test/tests/ide/jetbrains/gateway_test.go]()
- [test/tests/ide/jetbrains/warmup-indexing.sh]()

## Plugin Building and Deployment

The JetBrains backend plugin uses a multi-variant build system managed through Leeway and Gradle configurations.

### Build Variants and Compatibility

```mermaid
flowchart TD
    subgraph "Build Inputs"
        WORKSPACE["WORKSPACE.yaml<br/>Build Arguments"]
        GradleProps["gradle-*.properties<br/>Platform Versions"]
    end
    
    subgraph "Build Variants"
        PluginStable["plugin-stable<br/>JB_QUALIFIER=stable"]
        PluginLatest["plugin-latest<br/>JB_QUALIFIER=latest"] 
        PluginStableRider["plugin-stable-rider<br/>JB_QUALIFIER=stable-rider"]
        PluginLatestRider["plugin-latest-rider<br/>JB_QUALIFIER=latest"]
    end
    
    subgraph "Docker Images"
        StableImage["jb-backend-plugin:commit-*"]
        LatestImage["jb-backend-plugin:commit-*-latest"]
        StableRiderImage["jb-backend-plugin:commit-*-rider"]
        LatestRiderImage["jb-backend-plugin:commit-*-rider-latest"]
    end
    
    WORKSPACE --> PluginStable
    WORKSPACE --> PluginLatest
    GradleProps --> PluginStable
    GradleProps --> PluginLatest
    
    PluginStable --> StableImage
    PluginLatest --> LatestImage
    PluginStableRider --> StableRiderImage
    PluginLatestRider --> LatestRiderImage
```

### Build Configuration Details

Each variant has specific compatibility ranges defined in properties files:

| Variant | Properties File | Platform Version | Since Build | Until Build |
|---------|-----------------|------------------|-------------|-------------|
| stable | `gradle-stable.properties` | 251.26094.98 | 251.25410 | 251.* |
| latest | `gradle-latest.properties` | 252.18003.27 | 252.18003 | 252.* |
| stable-rider | `gradle-stable-rider.properties` | 2024.1 | 241.17890 | 241.* |
| latest-rider | `gradle-latest-rider.properties` | 2024.2 | 242.19533 | 242.* |

### Build Arguments from WORKSPACE.yaml

The build system uses arguments from `WORKSPACE.yaml` to specify IDE download URLs and versions:

```yaml
intellijDownloadUrl: "https://download.jetbrains.com/idea/ideaIU-2025.1.1.1.tar.gz"
golandDownloadUrl: "https://download.jetbrains.com/go/goland-2025.1.1.tar.gz"  
pycharmDownloadUrl: "https://download.jetbrains.com/python/pycharm-2025.1.1.1.tar.gz"
jbBackendVersion: "latest"
```

### Build Process Flow

```mermaid
sequenceDiagram
    participant Leeway as "Leeway Build System"
    participant Gradle as "Gradle Build"
    participant PluginVerifier as "JetBrains Plugin Verifier"
    participant Docker as "Docker Build"
    
    Leeway->>Gradle: Execute build.sh with JB_QUALIFIER
    Gradle->>Gradle: Load environment-specific properties
    Gradle->>Gradle: Exclude incompatible source sets
    
    alt NO_VERIFY_JB_PLUGIN != "true"
        Gradle->>PluginVerifier: runPluginVerifier task
        PluginVerifier->>Gradle: Validation results
    end
    
    Gradle->>Gradle: buildPlugin task
    Gradle->>Leeway: Built plugin artifact
    Leeway->>Docker: Build container image with plugin
```

### Source Set Management

The build system dynamically excludes source sets based on the target variant:

- **Environment exclusion**: Excludes `stable/` or `latest/` packages based on `environmentName`
- **Platform exclusion**: For Rider builds, excludes `GitpodForceUpdateMavenProjectsActivity.kt`
- **Resource management**: Uses platform-specific resource directories (`src/main/resources-rider`)

Sources:
- [components/ide/jetbrains/backend-plugin/BUILD.yaml:1-203]()
- [components/ide/jetbrains/backend-plugin/build.gradle.kts:35-45]()
- [components/ide/jetbrains/backend-plugin/gradle-stable.properties:1-12]()
- [components/ide/jetbrains/backend-plugin/gradle-latest.properties:1-12]()
- [components/ide/jetbrains/backend-plugin/build.sh:10-16]()
- [WORKSPACE.yaml:16-25]()

## Command-Line Integration

The JetBrains integration provides command-line functionality through the `idea-cli` tool:

- Opens files in the IDE from terminal commands
- Provides preview functionality for browser URLs
- Resolves port URLs correctly

This integration is handled by the `GitpodCLIService` which:
1. Processes HTTP requests from the CLI
2. Determines the appropriate action (open, preview)
3. Executes the action in the context of the current client session

Sources:
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodCLIService.kt]()
- [components/ide/jetbrains/backend-plugin/launch-dev-server.sh]()

---

# Page: VS Code Integration

# VS Code Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE.yaml](WORKSPACE.yaml)
- [components/gitpod-protocol/java/gradle.properties](components/gitpod-protocol/java/gradle.properties)
- [components/ide/jetbrains/backend-plugin/BUILD.yaml](components/ide/jetbrains/backend-plugin/BUILD.yaml)
- [components/ide/jetbrains/backend-plugin/build.gradle-latest.kts](components/ide/jetbrains/backend-plugin/build.gradle-latest.kts)
- [components/ide/jetbrains/backend-plugin/build.gradle-stable.kts](components/ide/jetbrains/backend-plugin/build.gradle-stable.kts)
- [components/ide/jetbrains/backend-plugin/build.gradle.kts](components/ide/jetbrains/backend-plugin/build.gradle.kts)
- [components/ide/jetbrains/backend-plugin/build.sh](components/ide/jetbrains/backend-plugin/build.sh)
- [components/ide/jetbrains/backend-plugin/gradle-latest-rider.properties](components/ide/jetbrains/backend-plugin/gradle-latest-rider.properties)
- [components/ide/jetbrains/backend-plugin/gradle-latest.properties](components/ide/jetbrains/backend-plugin/gradle-latest.properties)
- [components/ide/jetbrains/backend-plugin/gradle-stable-rider.properties](components/ide/jetbrains/backend-plugin/gradle-stable-rider.properties)
- [components/ide/jetbrains/backend-plugin/gradle-stable.properties](components/ide/jetbrains/backend-plugin/gradle-stable.properties)
- [components/ide/jetbrains/backend-plugin/gradle.properties](components/ide/jetbrains/backend-plugin/gradle.properties)
- [components/ide/jetbrains/backend-plugin/launch-dev-server.sh](components/ide/jetbrains/backend-plugin/launch-dev-server.sh)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodCLIService.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodCLIService.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodClientProjectSessionTracker.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodClientProjectSessionTracker.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/GitpodManager.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/icons/GitpodIcons.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/icons/GitpodIcons.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/internal/GitpodClientProjectSessionTracker.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/internal/GitpodClientProjectSessionTracker.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/services/HeartbeatService.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/io/gitpod/jetbrains/remote/services/HeartbeatService.kt)
- [components/ide/jetbrains/backend-plugin/src/main/kotlin/kotlinx/coroutines/guava/ListenableFuture.kt](components/ide/jetbrains/backend-plugin/src/main/kotlin/kotlinx/coroutines/guava/ListenableFuture.kt)
- [components/ide/jetbrains/backend-plugin/src/main/resources-latest/META-INF/extensions.xml](components/ide/jetbrains/backend-plugin/src/main/resources-latest/META-INF/extensions.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources-rider/META-INF/plugin.xml](components/ide/jetbrains/backend-plugin/src/main/resources-rider/META-INF/plugin.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources-stable/META-INF/extensions.xml](components/ide/jetbrains/backend-plugin/src/main/resources-stable/META-INF/extensions.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources/META-INF/plugin.xml](components/ide/jetbrains/backend-plugin/src/main/resources/META-INF/plugin.xml)
- [components/ide/jetbrains/backend-plugin/src/main/resources/icons/logo.svg](components/ide/jetbrains/backend-plugin/src/main/resources/icons/logo.svg)
- [components/ide/jetbrains/backend-plugin/src/test/kotlin/io/gitpod/jetbrains/remote/util/LocalHostUriTest.kt](components/ide/jetbrains/backend-plugin/src/test/kotlin/io/gitpod/jetbrains/remote/util/LocalHostUriTest.kt)
- [components/ide/jetbrains/launcher/BUILD.yaml](components/ide/jetbrains/launcher/BUILD.yaml)
- [components/ide/jetbrains/launcher/pkg/constant/version.go](components/ide/jetbrains/launcher/pkg/constant/version.go)
- [components/supervisor-api/java/gradle.properties](components/supervisor-api/java/gradle.properties)
- [dev/preview/workflow/preview/patch-ide-configmap.js](dev/preview/workflow/preview/patch-ide-configmap.js)
- [install/installer/pkg/components/ide-service/ide-configmap.json](install/installer/pkg/components/ide-service/ide-configmap.json)
- [install/installer/pkg/components/ide-service/ide_config_configmap.go](install/installer/pkg/components/ide-service/ide_config_configmap.go)
- [install/installer/pkg/components/workspace/ide/constants.go](install/installer/pkg/components/workspace/ide/constants.go)

</details>



This document covers Gitpod's VS Code integration system, which provides both web-based and desktop VS Code experiences within Gitpod workspaces. The system manages multiple VS Code versions, extensions, and deployment configurations through a layered container architecture.

For information about JetBrains IDE integration, see [JetBrains Integration](#6.2). For overall IDE configuration management, see [IDE Configuration System](#6.1).

## Architecture Overview

VS Code integration in Gitpod operates through a multi-layered system that supports both browser-based and desktop connection modes. The system manages VS Code versions, extensions, and runtime configurations through containerized images and Kubernetes ConfigMaps.

```mermaid
graph TB
    subgraph "Workspace Runtime"
        Supervisor["Supervisor<br/>Runtime Manager"]
        WSContent["Workspace Content<br/>/workspace"]
    end
    
    subgraph "VS Code Web Integration"
        CodeImage["ide/code<br/>Base VS Code Image"]
        CodeWebExt["ide/gitpod-code-web<br/>Web Extensions"]
        CodeHelper["ide/code-codehelper<br/>Helper Components"]
    end
    
    subgraph "VS Code Desktop Integration" 
        CodeDesktop["ide/code-desktop<br/>Desktop Connection"]
        CodeDesktopInsiders["ide/code-desktop-insiders<br/>Insiders Build"]
    end
    
    subgraph "Configuration Management"
        IDEConfigMap["ide-config ConfigMap<br/>Available IDE Options"]
        WorkspaceYAML["WORKSPACE.yaml<br/>Build Parameters"]
    end
    
    subgraph "Image Registry"
        ImageLayers["Container Image Layers<br/>Versioned Artifacts"]
    end
    
    WorkspaceYAML --> IDEConfigMap
    IDEConfigMap --> CodeImage
    IDEConfigMap --> CodeDesktop
    
    CodeImage --> CodeWebExt
    CodeImage --> CodeHelper
    
    CodeWebExt --> ImageLayers
    CodeHelper --> ImageLayers
    CodeDesktop --> ImageLayers
    
    Supervisor --> CodeImage
    Supervisor --> CodeDesktop
    WSContent --> Supervisor
```

Sources: [install/installer/pkg/components/ide-service/ide-configmap.json:1-248](), [install/installer/pkg/components/workspace/ide/constants.go:8-26](), [WORKSPACE.yaml:10-14]()

## VS Code Web Integration

The web-based VS Code integration runs entirely in the browser and consists of multiple container image layers that provide the core editor functionality and Gitpod-specific extensions.

### Core Components

The VS Code web integration uses a layered architecture with three primary components:

- **Base VS Code Image** (`ide/code`): Contains the core VS Code web application
- **Gitpod Web Extensions** (`ide/gitpod-code-web`): Gitpod-specific functionality and integrations  
- **Code Helper** (`ide/code-codehelper`): Additional helper components and tools

```mermaid
graph LR
    subgraph "VS Code Web Stack"
        BaseImage["ide/code<br/>Base VS Code"]
        WebExt["ide/gitpod-code-web<br/>Web Extensions"]
        Helper["ide/code-codehelper<br/>Helper Components"]
    end
    
    subgraph "Configuration"
        ConfigMap["ide-config ConfigMap"]
        VersionList["Multiple VS Code Versions<br/>1.86.2 to 1.101.2"]
        ImageLayers["imageLayers Array<br/>Layer References"]
    end
    
    ConfigMap --> BaseImage
    ConfigMap --> VersionList
    VersionList --> ImageLayers
    ImageLayers --> WebExt
    ImageLayers --> Helper
    
    BaseImage --> WebExt
    WebExt --> Helper
```

Sources: [install/installer/pkg/components/ide-service/ide-configmap.json:4-21](), [install/installer/pkg/components/workspace/ide/constants.go:8-11]()

### Version Management

VS Code web supports extensive version management with over 20 different versions available simultaneously. Each version maintains its own image layers:

| Version | Base Image | Web Extension | Helper |
|---------|------------|---------------|---------|
| 1.101.2 | `ide/code:commit-fe29f3040155d94e7dc864784fba21fd07b1859f` | `gitpod-code-web:commit-175fb0bebdc172d8af798007d86db475c38ecf07` | `code-codehelper:commit-c5a55dd02ababa6e40372e6f9aa03ae62afa30d6` |
| 1.100.2 | `ide/code:commit-175fb0bebdc172d8af798007d86db475c38ecf07` | `gitpod-code-web:commit-175fb0bebdc172d8af798007d86db475c38ecf07` | `code-codehelper:commit-301f1b73da68f23b17e0516e3e4969c56bf434a3` |
| 1.99.3 | `ide/code:commit-e62d71dde81f736d8a4c6b07c5483e5caed40d7b` | `gitpod-code-web:commit-e62d71dde81f736d8a4c6b07c5483e5caed40d7b` | `code-codehelper:commit-6385d6f4c904ce2b8d298c5f8c115090aa5f6488` |

Sources: [install/installer/pkg/components/ide-service/ide-configmap.json:22-63]()

## VS Code Desktop Integration

VS Code desktop integration allows users to connect their local VS Code installation to remote Gitpod workspaces. This includes both stable and insiders builds.

### Desktop Components

```mermaid
graph TB
    subgraph "Desktop VS Code Options"
        CodeDesktop["code-desktop<br/>Stable Build"]
        CodeDesktopInsiders["code-desktop-insiders<br/>Insiders Build"]
    end
    
    subgraph "Configuration Structure"
        DesktopConfig["Desktop IDE Configuration<br/>Type: desktop"]
        ImageVersions["Versioned Images<br/>DesktopIdeImages"]
        LatestImages["Latest Image Resolution<br/>ResolveLatest Flag"]
    end
    
    subgraph "Connection Flow"
        LocalVSCode["Local VS Code Client"]
        RemoteConnection["Remote Connection<br/>SSH/Tunnel"]
        WorkspaceBackend["Workspace Backend<br/>Language Servers"]
    end
    
    DesktopConfig --> CodeDesktop
    DesktopConfig --> CodeDesktopInsiders
    ImageVersions --> DesktopConfig
    LatestImages --> ImageVersions
    
    LocalVSCode --> RemoteConnection
    RemoteConnection --> CodeDesktop
    CodeDesktop --> WorkspaceBackend
```

Sources: [install/installer/pkg/components/ide-service/ide-configmap.json:261-268](), [install/installer/pkg/components/workspace/ide/constants.go:12-13]()

## Configuration System

The VS Code configuration system uses Kubernetes ConfigMaps generated from Go templates to manage available IDE options and versions.

### ConfigMap Generation

The `GenerateIDEConfigmap` function in Go creates the runtime configuration:

```mermaid
graph TD
    subgraph "Configuration Inputs"
        WorkspaceYAML["WORKSPACE.yaml<br/>Build Parameters"]
        VersionManifest["Version Manifest<br/>Component Versions"]
        ResolveLatest["ResolveLatest Flag<br/>Latest vs Bundled"]
    end
    
    subgraph "Template Processing"
        IDETemplate["ide-configmap.json<br/>Go Template"]
        ConfigStruct["ConfigTemplate Struct<br/>Repository, Versions, Images"]
        TemplateExec["Template Execution<br/>tmpl.Execute()"]
    end
    
    subgraph "Generated Output"
        IDEConfig["IDEConfig Struct<br/>Parsed JSON"]
        K8sConfigMap["Kubernetes ConfigMap<br/>ide-config"]
        ValidatedConfig["Validated Configuration<br/>Browser/Desktop Checks"]
    end
    
    WorkspaceYAML --> ConfigStruct
    VersionManifest --> ConfigStruct
    ResolveLatest --> ConfigStruct
    
    ConfigStruct --> IDETemplate
    IDETemplate --> TemplateExec
    TemplateExec --> IDEConfig
    IDEConfig --> ValidatedConfig
    ValidatedConfig --> K8sConfigMap
```

Sources: [install/installer/pkg/components/ide-service/ide_config_configmap.go:28-123](), [WORKSPACE.yaml:10-14]()

### Image Resolution Logic

The system uses a flexible image resolution strategy that can switch between latest and bundled versions:

```go
resolveLatestImage := func(name string, tag string, bundledLatest versions.Versioned) string {
    resolveLatest := true
    if ctx.Config.Components != nil && ctx.Config.Components.IDE != nil && ctx.Config.Components.IDE.ResolveLatest != nil {
        resolveLatest = *ctx.Config.Components.IDE.ResolveLatest
    }
    if resolveLatest {
        return ctx.ImageName(ctx.Config.Repository, name, tag)
    }
    return ctx.ImageName(ctx.Config.Repository, name, bundledLatest.Version)
}
```

Sources: [install/installer/pkg/components/ide-service/ide_config_configmap.go:29-38]()

## Image Management

VS Code images are managed through a container registry with specific naming conventions and layered architectures.

### Image Constants and Naming

The system defines standard image names through Go constants:

| Constant | Image Path | Purpose |
|----------|------------|---------|
| `CodeIDEImage` | `ide/code` | Base VS Code web application |
| `CodeHelperIDEImage` | `ide/code-codehelper` | Helper components and utilities |
| `CodeWebExtensionImage` | `ide/gitpod-code-web` | Gitpod-specific web extensions |
| `CodeDesktopIDEImage` | `ide/code-desktop` | Desktop connection components |
| `CodeDesktopInsidersIDEImage` | `ide/code-desktop-insiders` | Insiders desktop build |

Sources: [install/installer/pkg/components/workspace/ide/constants.go:8-13]()

### Build Parameters

The build system uses parameters from `WORKSPACE.yaml` to control VS Code integration:

```yaml
codeCommit: bbd81e3f7202bb6b506c62afc097bf57e33bd11f
codeVersion: 1.102.3
codeQuality: stable
codeWebExtensionCommit: 3953e8160fffa97dd4a4509542b4bf7ff9b704cd
```

These parameters influence the generated container images and ConfigMap entries for VS Code versions.

Sources: [WORKSPACE.yaml:10-13]()

### Preview Environment Patching

The system includes special handling for preview environments that patches image references:

```mermaid
graph LR
    subgraph "Preview Environment"
        PatchScript["patch-ide-configmap.js<br/>Image Reference Patching"]
        SourceImages["gitpod-dev-artifact<br/>Development Images"]
        TargetImages["gitpod-core-dev<br/>Core Images"]
    end
    
    subgraph "VS Code Image Patching"
        CodeImages["VS Code Image References<br/>code, code1_85"]
        LayerPatching["Image Layer Patching<br/>imageLayers Array"]
        VersionPatching["Version Array Patching<br/>versions[].image"]
    end
    
    PatchScript --> SourceImages
    SourceImages --> TargetImages
    PatchScript --> CodeImages
    CodeImages --> LayerPatching
    CodeImages --> VersionPatching
```

Sources: [dev/preview/workflow/preview/patch-ide-configmap.js:46-54]()