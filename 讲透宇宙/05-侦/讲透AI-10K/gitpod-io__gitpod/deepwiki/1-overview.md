<!-- source: DeepWiki mcp.deepwiki.com · repo gitpod-io/gitpod · page 1 Overview · fetched 2026-11-19 -->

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

