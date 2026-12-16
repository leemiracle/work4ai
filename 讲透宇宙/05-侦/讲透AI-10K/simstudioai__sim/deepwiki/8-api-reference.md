<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · page 8 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [apps/sim/app/api/folders/[id]/duplicate/route.ts](apps/sim/app/api/folders/[id]/duplicate/route.ts)
- [apps/sim/app/api/folders/[id]/route.test.ts](apps/sim/app/api/folders/[id]/route.test.ts)
- [apps/sim/app/api/folders/[id]/route.ts](apps/sim/app/api/folders/[id]/route.ts)
- [apps/sim/app/api/folders/route.test.ts](apps/sim/app/api/folders/route.test.ts)
- [apps/sim/app/api/folders/route.ts](apps/sim/app/api/folders/route.ts)
- [apps/sim/app/api/knowledge/[id]/documents/[documentId]/chunks/[chunkId]/route.ts](apps/sim/app/api/knowledge/[id]/documents/[documentId]/chunks/[chunkId]/route.ts)
- [apps/sim/app/api/knowledge/[id]/documents/[documentId]/route.ts](apps/sim/app/api/knowledge/[id]/documents/[documentId]/route.ts)
- [apps/sim/app/api/schedules/[id]/route.test.ts](apps/sim/app/api/schedules/[id]/route.test.ts)
- [apps/sim/app/api/schedules/[id]/route.ts](apps/sim/app/api/schedules/[id]/route.ts)
- [apps/sim/app/api/schedules/route.test.ts](apps/sim/app/api/schedules/route.test.ts)
- [apps/sim/app/api/schedules/route.ts](apps/sim/app/api/schedules/route.ts)
- [apps/sim/app/api/workflows/[id]/duplicate/route.ts](apps/sim/app/api/workflows/[id]/duplicate/route.ts)
- [apps/sim/app/api/workflows/[id]/route.test.ts](apps/sim/app/api/workflows/[id]/route.test.ts)
- [apps/sim/app/api/workflows/[id]/route.ts](apps/sim/app/api/workflows/[id]/route.ts)
- [apps/sim/app/api/workflows/[id]/state/route.ts](apps/sim/app/api/workflows/[id]/state/route.ts)
- [apps/sim/app/api/workflows/[id]/variables/route.test.ts](apps/sim/app/api/workflows/[id]/variables/route.test.ts)
- [apps/sim/app/api/workflows/[id]/variables/route.ts](apps/sim/app/api/workflows/[id]/variables/route.ts)
- [apps/sim/app/api/workflows/route.test.ts](apps/sim/app/api/workflows/route.test.ts)
- [apps/sim/app/api/workflows/route.ts](apps/sim/app/api/workflows/route.ts)
- [apps/sim/app/api/workspaces/[id]/visit/route.test.ts](apps/sim/app/api/workspaces/[id]/visit/route.test.ts)
- [apps/sim/app/api/workspaces/[id]/visit/route.ts](apps/sim/app/api/workspaces/[id]/visit/route.ts)
- [apps/sim/app/api/workspaces/route.ts](apps/sim/app/api/workspaces/route.ts)
- [apps/sim/app/o/[organizationId]/components/organization-sidebar/hooks/use-organization-workspaces.ts](apps/sim/app/o/[organizationId]/components/organization-sidebar/hooks/use-organization-workspaces.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/time-input/time-input.tsx](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/panel/components/editor/components/sub-block/components/time-input/time-input.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/hooks/use-workflow-operations.ts](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/hooks/use-workflow-operations.ts)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/hooks/use-workspace-management.test.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/hooks/use-workspace-management.test.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/hooks/use-workspace-management.ts](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/hooks/use-workspace-management.ts)
- [apps/sim/app/workspace/[workspaceId]/w/hooks/use-delete-folder.ts](apps/sim/app/workspace/[workspaceId]/w/hooks/use-delete-folder.ts)
- [apps/sim/app/workspace/[workspaceId]/w/hooks/use-duplicate-folder.ts](apps/sim/app/workspace/[workspaceId]/w/hooks/use-duplicate-folder.ts)
- [apps/sim/app/workspace/[workspaceId]/w/hooks/use-duplicate-workflow.ts](apps/sim/app/workspace/[workspaceId]/w/hooks/use-duplicate-workflow.ts)
- [apps/sim/hooks/queries/folders.test.ts](apps/sim/hooks/queries/folders.test.ts)
- [apps/sim/hooks/queries/folders.ts](apps/sim/hooks/queries/folders.ts)
- [apps/sim/hooks/queries/utils/top-insertion-sort-order.ts](apps/sim/hooks/queries/utils/top-insertion-sort-order.ts)
- [apps/sim/hooks/queries/workflows.ts](apps/sim/hooks/queries/workflows.ts)
- [apps/sim/hooks/queries/workspace.ts](apps/sim/hooks/queries/workspace.ts)
- [apps/sim/lib/api/contracts/schedules.ts](apps/sim/lib/api/contracts/schedules.ts)
- [apps/sim/lib/messaging/email/unsubscribe.test.ts](apps/sim/lib/messaging/email/unsubscribe.test.ts)
- [apps/sim/lib/workflows/persistence/duplicate.test.ts](apps/sim/lib/workflows/persistence/duplicate.test.ts)
- [apps/sim/lib/workflows/schedules/utils.test.ts](apps/sim/lib/workflows/schedules/utils.test.ts)
- [apps/sim/lib/workflows/schedules/utils.ts](apps/sim/lib/workflows/schedules/utils.ts)
- [apps/sim/lib/workflows/utils.test.ts](apps/sim/lib/workflows/utils.test.ts)
- [apps/sim/stores/folders/store.ts](apps/sim/stores/folders/store.ts)

</details>



This document provides a comprehensive overview of the Sim Studio REST API architecture, authentication patterns, request/response conventions, and endpoint structure. Sim Studio’s API follows RESTful principles and is implemented using Next.js API routes with strict request validation, authorization, and consistent error handling [apps/sim/app/api/workflows/[id]/state/route.ts:23-87](), [apps/sim/app/api/workflows/[id]/route.ts:37-80]().

For detailed endpoint specifications by category, see the child pages:

- [Workflow APIs](#8.1) — Document workflow CRUD endpoints, state management, duplicate, and variable APIs.  
- [Execution APIs](#8.2) — Document POST /api/workflows/[id]/execute, execution parameters, async jobs, and response formats.  
- [Deployment APIs](#8.3) — Document workflow deployment endpoints and versioning APIs.  
- [Copilot & Mothership APIs](#8.4) — Document copilot/mothership chat endpoints, SSE event streams, and checkpoint APIs.  
- [Webhook & Trigger APIs](#8.5) — Document POST /api/webhooks/trigger/[path], webhook verification, and trigger configuration APIs.  
- [Logs & Analytics APIs](#8.6) — Document GET /api/logs, /api/v1/logs with cursor pagination, export, and filtering parameters.  
- [Workspace & Organization APIs](#8.7) — Document workspace management, invitation, membership, and permission APIs.  
- [Authentication APIs](#8.8) — Document Better Auth endpoints, session management, hybrid/internal auth, and OAuth callback handling.  
- [MCP Server & A2A Protocol APIs](#8.9) — Document exposing workflows as MCP servers (/api/mcp/serve) and agent-to-agent protocol endpoints, discovery, and task management.  
- [V2 APIs & OpenAPI (CLI/SDK)](#8.10) — Document the /api/v2 surface: conventions, contracts, OpenAPI generation, and how the CLI/SDKs consume v2 endpoints.

---

## API Architecture Overview

The Sim Studio API is modularized into distinct RESTful endpoint groups, exposed as Next.js API routes. Each group encapsulates a logical feature area and handles strict request validation and authorization:

```mermaid
graph TB
    subgraph "Public & Execution APIs"
        WF_API["/api/workflows/*\nWorkflow CRUD & State"]
        EXEC_API["/api/workflows/[id]/execute\nExecute Workflow"]
        LOGS_API["/api/logs\nExecution Logs"]
        WEBHOOK_API["/api/webhooks/trigger/[path]\nWebhook Ingestion"]
    end
    
    subgraph "User & Assistant APIs"
        COPILOT_API["/api/copilot/chat\nAI Assistant Chat"]
        SCHEDULES_API["/api/schedules/*\nCron & Scheduled Jobs"]
    end
    
    subgraph "Auth & Security"
        AUTH_API["/api/auth/*\nBetter Auth"]
        OAUTH_API["/api/auth/oauth2/*\nOAuth2 Providers"]
    end
    
    subgraph "Workspace & System"
        WS_API["/api/workspaces/*\nWorkspace Management"]
        FOLDER_API["/api/folders/*\nFolder & File Organization"]
    end
```

This logical grouping promotes clean separation of concerns and maintains extensibility across services.

Sources:  
[apps/sim/app/api/workflows/[id]/state/route.ts:23-87](),  
[apps/sim/app/api/workflows/[id]/route.ts:37-80]()

---

## Authentication & Authorization

### Hybrid Authentication Model

Sim supports hybrid authentication on API endpoints, supporting:

- **Browser sessions:** Handled via Better Auth, using cookie-based session management.  
- **Programmatic access:** Supports API key or internal JWT authentication for automated access.

Authentication is commonly enforced using `checkSessionOrInternalAuth`, which validates user sessions or API keys against backend stores such as PostgreSQL user/session and API key tables [apps/sim/app/api/workflows/[id]/state/route.ts:28-31](), [apps/sim/app/api/workflows/route.ts:31-36]().

```mermaid
sequenceDiagram
    participant Client
    participant API as "Next.js API Route"
    participant Auth as "checkSessionOrInternalAuth()"
    participant DB as "PostgreSQL (user/session/api_key)"
    
    Client->>API: HTTP Request with session cookie or API key
    API->>Auth: Validate Authentication
    Auth->>DB: Query user/session or api_key tables
    DB-->>Auth: Return user/workspace context
    Auth-->>API: Authentication success or failure
    
    alt Valid Authentication
        API->>API: Proceed with request processing
        API-->>Client: 2xx Success Response
    else Unauthorized
        API-->>Client: 401 Unauthorized
    else Forbidden
        API-->>Client: 403 Forbidden
    end
```

### Authorization

Once authenticated, the API routes enforce fine-grained authorization checks based on workspace and workflow permissions. Functions such as `getUserEntityPermissions` and `authorizeWorkflowByWorkspacePermission` validate user rights before allowing data access or modifications [apps/sim/app/api/workflows/route.ts:108-118](), [apps/sim/app/api/workspaces/[id]/route.ts:35-38]().

Sources:  
[apps/sim/app/api/workflows/[id]/state/route.ts:28-40](),  
[apps/sim/app/api/workflows/route.ts:31-61](),  
[apps/sim/app/api/workspaces/[id]/route.ts:35-38]()

---

## Summary of API Groups

### Workflow & Execution APIs

This grouping manages core workflow entities and execution:

- **Workflow APIs:** Provide CRUD operations on workflows, including create, read, update, and delete. They handle detailed workflow definition reading and updating, as well as state persistence via `/api/workflows/[id]/state` which reads and writes the normalized workflow state comprising blocks, edges, loops, parallels, and variables. Workflow duplication is supported through a dedicated endpoint [apps/sim/app/api/workflows/[id]/state/route.ts:23-141](), [apps/sim/app/api/workflows/[id]/route.ts:37-80](), [apps/sim/app/api/workflows/[id]/duplicate/route.ts:16-137]().  
- **Execution APIs:** Manage starting workflow executions at `/api/workflows/[id]/execute`—supporting both synchronous and asynchronous modes, parameter injection, job tracking, and streaming partial results.  
- **Deployment APIs:** Provide workflow deployment lifecycle management including publishing, versioning, rollbacks, and deployment metadata tracking.

For details, see [Workflow APIs](#8.1), [Execution APIs](#8.2), and [Deployment APIs](#8.3).

Sources:  
[apps/sim/app/api/workflows/[id]/state/route.ts:23-141](),  
[apps/sim/app/api/workflows/[id]/route.ts:37-80](),  
[apps/sim/app/api/workflows/[id]/duplicate/route.ts:16-137]()

### Intelligence & Trigger APIs

- **Copilot & Mothership APIs:** Implement the AI assistant chat backend, including SSE streaming of chat events, checkpoint management, and contextual resource handling to power conversational workflows.  
- **Webhook & Trigger APIs:** Handle incoming webhook events via `/api/webhooks/trigger/[path]`, webhook verification, event deduplication, and configuration of workflow triggers based on external signals or schedules.  
- **Logs & Analytics APIs:** Expose endpoints like `/api/logs` and `/api/v1/logs` offering cursor-based pagination, filtering, real-time query, and log export functionality for workflow executions and system telemetry.

For details, see [Copilot & Mothership APIs](#8.4), [Webhook & Trigger APIs](#8.5), and [Logs & Analytics APIs](#8.6).

Sources:  
[apps/sim/app/api/schedules/route.ts:23-120]()

### Workspace, Authentication & System APIs

- **Workspace & Organization APIs:** Manage workspace entities, including creating, updating, deleting, listing workspaces, as well as managing invitations, memberships, and role-based access controls. Folder APIs support hierarchical organization of resources like workflows within workspaces [apps/sim/app/api/workspaces/route.ts:28-182](), [apps/sim/app/api/folders/route.ts:18-128]().  
- **Authentication APIs:** Integrate Better Auth for session management, token renewal, hybrid auth, and OAuth provider callback handling.  
- **MCP Server & A2A Protocol APIs:** Enable exposing workflows as MCP servers (`/api/mcp/serve`) for Model Context Protocol integrations and provide agent-to-agent communication and task management protocols.  
- **V2 APIs & OpenAPI (CLI/SDK):** Provide a schema-driven `/api/v2` API surface with strict contract enforcement, automated OpenAPI spec generation, and consumption by CLI and SDK clients for type-safe and versioned API interactions [packages/sim-cli/src/generated/v2-api.ts:1-15]().

For details, see [Workspace & Organization APIs](#8.7), [Authentication APIs](#8.8), [MCP Server & A2A Protocol APIs](#8.9), and [V2 APIs & OpenAPI (CLI/SDK)](#8.10).

Sources:  
[apps/sim/app/api/workspaces/route.ts:28-182](),  
[apps/sim/app/api/folders/route.ts:18-128](),  
[packages/sim-cli/src/generated/v2-api.ts:1-15]()

---

## Error Handling & Validation

Sim enforces strict input validation and robust error handling:

| Status Code | Description                     | Example Reference                             |
|-------------|---------------------------------|-----------------------------------------------|
| 400         | Validation or parameter error    | [apps/sim/app/api/workflows/[id]/state/route.ts:107-108]() |
| 401         | Unauthorized                    | [apps/sim/app/api/workflows/[id]/state/route.ts:28-31]()   |
| 403         | Forbidden (permission denied)  | [apps/sim/app/api/workflows/[id]/state/route.ts:38-40]()   |
| 404         | Resource not found              | [apps/sim/app/api/workflows/[id]/state/route.ts:55-57]()   |
| 500         | Internal server error           | [apps/sim/app/api/workflows/[id]/state/route.ts:80-85]()   |

All endpoints use `parseRequest` to validate input against Zod contracts and return structured error responses for malformed requests [apps/sim/app/api/workflows/[id]/state/route.ts:107-108](), [apps/sim/app/api/workflows/[id]/route.ts:107-110]().

Sources:  
[apps/sim/app/api/workflows/[id]/state/route.ts:28-85](),  
[apps/sim/app/api/workflows/[id]/route.ts:107-110]()

---

## Bridging Natural Language and Code Entities: Two Diagrams

### Diagram 1: User Interaction to Workflow State Persistence

This diagram shows the journey of a user editing a workflow in the client UI, the use of internal React state/store, the API route handling the request, the persistence logic, and finally the normalized database tables where the workflow state's blocks, edges, loops, parallels, and variables are saved:

```mermaid
graph TD
    User["User edits and saves Workflow canvas"]
    EditorUI["Workflow Editor UI component"]
    WorkflowStore["WorkflowRegistry store"]
    APIStatePUT["PUT /api/workflows/[id]/state route handler"]
    Persistence["saveWorkflowNormalizedState() function"]
    DB["PostgreSQL normalized workflow tables"]

    User --> EditorUI
    EditorUI --> WorkflowStore
    WorkflowStore --> APIStatePUT
    APIStatePUT --> Persistence
    Persistence --> DB
```

This highlights the backend route logic that processes workflow state saving ensuring authorization and transactional consistency [apps/sim/app/api/workflows/[id]/state/route.ts:93-141]().

Sources:  
[apps/sim/app/api/workflows/[id]/state/route.ts:93-141]()

### Diagram 2: Workflow Creation Request Flow

This flow illustrates how a client's request to create a new workflow travels through authentication, permission checks, orchestration service, and finally persists the new workflow in the database:

```mermaid
graph TD
    Client["Client sends POST /api/workflows request"]
    WorkflowAPI["POST /api/workflows route handler"]
    AuthCheck["checkSessionOrInternalAuth()"]
    PermissionCheck["getUserEntityPermissions()"]
    PerformCreate["performCreateWorkflow() orchestration"]
    DB["PostgreSQL workflow table"]

    Client --> WorkflowAPI
    WorkflowAPI --> AuthCheck
    AuthCheck --> PermissionCheck
    PermissionCheck --> PerformCreate
    PerformCreate --> DB
```

This shows the strict authorization and delegation layers involved in creating a workflow resource, including folder mutability assertions and telemetry event capture [apps/sim/app/api/workflows/route.ts:75-138]().

Sources:  
[apps/sim/app/api/workflows/route.ts:75-138]()

---

## Next Steps

For detailed endpoint descriptions, input/output schemas, and usage scenarios, consult the child pages below:

- [Workflow APIs](#8.1)  
- [Execution APIs](#8.2)  
- [Deployment APIs](#8.3)  
- [Copilot & Mothership APIs](#8.4)  
- [Webhook & Trigger APIs](#8.5)  
- [Logs & Analytics APIs](#8.6)  
- [Workspace & Organization APIs](#8.7)  
- [Authentication APIs](#8.8)  
- [MCP Server & A2A Protocol APIs](#8.9)  
- [V2 APIs & OpenAPI (CLI/SDK)](#8.10)

Sources summary:  
- [apps/sim/app/api/workflows/[id]/state/route.ts:23-141]()  
- [apps/sim/app/api/workflows/[id]/route.ts:37-80]()  
- [apps/sim/app/api/workflows/route.ts:17-189]()  
- [apps/sim/app/api/workflows/[id]/duplicate/route.ts:16-137]()  
- [apps/sim/app/api/workflows/[id]/variables/route.ts:22-171]()  
- [apps/sim/app/api/workspaces/route.ts:28-182]()  
- [apps/sim/app/api/folders/route.ts:18-128]()  
- [apps/sim/app/api/schedules/route.ts:23-120]()  
- [packages/sim-cli/src/generated/v2-api.ts:1-15]()

---

