<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 10 Developer API · fetched 2026-11-16 -->

# Developer API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/models/workspaceThread.js](frontend/src/models/workspaceThread.js)
- [server/endpoints/api/admin/index.js](server/endpoints/api/admin/index.js)
- [server/endpoints/api/document/index.js](server/endpoints/api/document/index.js)
- [server/endpoints/api/openai/index.js](server/endpoints/api/openai/index.js)
- [server/endpoints/api/system/index.js](server/endpoints/api/system/index.js)
- [server/endpoints/api/workspace/index.js](server/endpoints/api/workspace/index.js)
- [server/endpoints/api/workspaceThread/index.js](server/endpoints/api/workspaceThread/index.js)
- [server/endpoints/workspaceThreads.js](server/endpoints/workspaceThreads.js)
- [server/models/invite.js](server/models/invite.js)
- [server/swagger/openapi.json](server/swagger/openapi.json)
- [server/utils/chats/agents.js](server/utils/chats/agents.js)

</details>



The Developer API provides programmatic access to AnythingLLM functionality through RESTful HTTP endpoints. It enables external applications, scripts, and integrations to manage workspaces, upload documents, execute chats, and perform administrative operations. All endpoints are documented using OpenAPI 3.0 and served via Swagger UI.

For authentication and user management concepts, see [System Administration](#4). For the internal endpoints used by the frontend UI, see [Frontend Architecture](#11). This page focuses specifically on the `/api/v1/*` endpoints designed for external programmatic access.

## API Architecture

The Developer API is organized into distinct endpoint groups, each handling a specific domain of functionality. All endpoints are prefixed with `/api/v1/` and require authentication via API key (except system health checks).

### API Entry Points

```mermaid
graph TB
    subgraph "API Endpoint Groups"
        Auth["/v1/auth<br/>Authentication"]
        WS["/v1/workspace/*<br/>Workspace Operations"]
        Doc["/v1/document/*<br/>Document Management"]
        Admin["/v1/admin/*<br/>Admin Operations"]
        Sys["/v1/system/*<br/>System Settings"]
        Thread["/v1/workspace/:slug/thread/*<br/>Thread Operations"]
        OpenAI["/v1/openai/*<br/>OpenAI-Compatible"]
        Embed["/v1/embed/*<br/>Embed Widgets"]
    end
    
    subgraph "Middleware Layer"
        ValidKey["validApiKey()<br/>server/utils/middleware/validApiKey"]
        ReqBody["reqBody()<br/>server/utils/http"]
        FileUpload["handleAPIFileUpload<br/>Multer Middleware"]
    end
    
    subgraph "Handler Functions"
        ApiWorkspace["apiWorkspaceEndpoints()<br/>server/endpoints/api/workspace"]
        ApiDoc["apiDocumentEndpoints()<br/>server/endpoints/api/document"]
        ApiAdmin["apiAdminEndpoints()<br/>server/endpoints/api/admin"]
        ApiSystem["apiSystemEndpoints()<br/>server/endpoints/api/system"]
        ApiThread["apiWorkspaceThreadEndpoints()<br/>server/endpoints/api/workspaceThread"]
        ApiOpenAI["apiOpenAICompatibleEndpoints()<br/>server/endpoints/api/openai"]
        ApiEmbed["apiEmbedEndpoints()<br/>server/endpoints/api/embed"]
    end
    
    WS --> ValidKey
    Doc --> ValidKey
    Admin --> ValidKey
    Sys --> ValidKey
    Thread --> ValidKey
    OpenAI --> ValidKey
    Embed --> ValidKey
    
    ValidKey --> ApiWorkspace
    ValidKey --> ApiDoc
    ValidKey --> ApiAdmin
    ValidKey --> ApiSystem
    ValidKey --> ApiThread
    ValidKey --> ApiOpenAI
    ValidKey --> ApiEmbed
    
    Doc --> FileUpload
    FileUpload --> ApiDoc
```

**Diagram: API Endpoint Organization and Middleware Flow**

Sources: [server/endpoints/api/workspace/index.js:25-27](), [server/endpoints/api/document/index.js:47-48](), [server/endpoints/api/admin/index.js:12-14](), [server/endpoints/api/system/index.js:13-15](), [server/endpoints/api/workspaceThread/index.js:18-20](), [server/endpoints/api/openai/index.js:16-17]()

### OpenAPI Specification

The complete API is documented in an OpenAPI 3.0 specification file that defines all endpoints, request/response schemas, and authentication requirements.

| Property | Value |
|----------|-------|
| Specification File | `server/swagger/openapi.json` |
| OpenAPI Version | 3.0.0 |
| Base Path | `/api` |
| Authentication | Bearer token via `Authorization` header |
| Documentation UI | Swagger UI (auto-generated) |

The specification includes schema definitions for common response types like `InvalidAPIKey` which are referenced throughout endpoint definitions using `$ref` notation.

Sources: [server/swagger/openapi.json:1-12](), [server/swagger/openapi.json:40-48]()

## Authentication System

All Developer API endpoints (except `/v1/auth` itself) require authentication via API key. The authentication mechanism differs from the session-based authentication used by the frontend UI. For details, see [API Overview and Authentication](#10.1).

### Authentication Endpoint

The `/v1/auth` endpoint verifies if a provided API key is valid:

```
GET /v1/auth
Authorization: Bearer <api-key>
```

**Response (200 OK):**
```json
{
  "authenticated": true
}
```

**Response (403 Forbidden):**
```json
{
  "error": "Invalid API Key"
}
```

Sources: [server/swagger/openapi.json:14-51]()

### API Key Management

API keys are managed differently depending on the system mode. In Multi-User mode, the API provides specific endpoints for user and role management.

| System Mode | API Key Location | Management Interface |
|-------------|------------------|---------------------|
| Single-User | Environment variable or database | Settings UI |
| Multi-User | Database (`api_keys` table) | Admin API endpoints |

Sources: [server/endpoints/api/admin/index.js:15-132](), [server/swagger/openapi.json:53-91]()

## Workspace Endpoints

Workspace endpoints provide CRUD operations for workspaces, chat functionality, document association, and vector search capabilities. For details, see [Workspace API Endpoints](#10.2).

### Workspace Management Operations

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/v1/workspace/new` | POST | Create a new workspace |
| `/v1/workspaces` | GET | List all workspaces |
| `/v1/workspace/:slug` | GET | Get workspace by slug |
| `/v1/workspace/:slug` | DELETE | Delete workspace |

Sources: [server/endpoints/api/workspace/index.js:28-250]()

### Creating a Workspace

```
POST /v1/workspace/new
Content-Type: application/json
Authorization: Bearer <api-key>

{
  "name": "My New Workspace",
  "similarityThreshold": 0.7,
  "openAiTemp": 0.7,
  "openAiHistory": 20,
  "openAiPrompt": "Custom prompt for responses",
  "queryRefusalResponse": "Custom refusal message",
  "chatMode": "chat",
  "topN": 4
}
```

The workspace creation handler at [server/endpoints/api/workspace/index.js:78-107]() invokes `Workspace.new()` with the provided configuration and logs telemetry events via `Telemetry.sendTelemetry`.

## Document Endpoints

Document endpoints handle file uploads, link scraping, raw text ingestion, and document management operations. For details, see [Document API Endpoints](#10.3).

### Document Upload Methods

| Endpoint | Method | Content-Type | Description |
|----------|--------|--------------|-------------|
| `/v1/document/upload` | POST | multipart/form-data | Upload file to default folder |
| `/v1/document/upload/:folderName` | POST | multipart/form-data | Upload file to specific folder |
| `/v1/document/upload-link` | POST | application/json | Scrape and process URL |
| `/v1/document/raw-text` | POST | application/json | Create document from raw text |

Sources: [server/endpoints/api/document/index.js:50-619]()

### File Upload Flow

```mermaid
sequenceDiagram
    participant Client
    participant Endpoint as "POST /v1/document/upload"
    participant Multer as "handleAPIFileUpload"
    participant Collector as "CollectorApi"
    participant DocModel as "Document Model"
    
    Client->>Endpoint: "Multipart form with file"
    Endpoint->>Multer: "Process upload via multer"
    Multer-->>Endpoint: "file metadata"
    
    Endpoint->>Collector: "online()"
    Collector-->>Endpoint: "true"
    
    Endpoint->>Collector: "processDocument(originalname, metadata)"
    Collector-->>Endpoint: "{success, documents}"
    
    alt "addToWorkspaces provided"
        Endpoint->>DocModel: "api.uploadToWorkspace(slugs, location)"
    end
    
    Endpoint->>Client: "200 - {success: true, documents}"
```

**Diagram: Document Upload and Processing Flow**

Sources: [server/endpoints/api/document/index.js:119-171]()

## Admin Endpoints

Admin endpoints provide user management, invitation handling, workspace permissions, and system-wide administrative operations. For details, see [Admin API Endpoints](#10.4).

### User Management

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/v1/admin/users` | GET | List all users |
| `/v1/admin/users/new` | POST | Create new user |
| `/v1/admin/users/:id` | POST | Update user by ID |
| `/v1/admin/users/:id` | DELETE | Delete user by ID |

Sources: [server/endpoints/api/admin/index.js:41-268]()

## OpenAI-Compatible Endpoints

The OpenAI-compatible endpoints provide an interface that mimics OpenAI's API structure, allowing existing OpenAI client libraries to work with AnythingLLM. For details, see [OpenAI-Compatible API](#10.5).

### Endpoint Mapping

| AnythingLLM Endpoint | OpenAI Equivalent | Description |
|---------------------|-------------------|-------------|
| `/v1/openai/models` | `/v1/models` | List available models (workspaces) |
| `/v1/openai/chat/completions` | `/v1/chat/completions` | Chat completions |
| `/v1/openai/embeddings` | `/v1/embeddings` | Generate embeddings |

Sources: [server/endpoints/api/openai/index.js:19-216]()

## System Endpoints

System endpoints provide access to configuration settings, vector database statistics, chat exports, and document removal operations.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/v1/system` | GET | Get all current system settings |
| `/v1/system/update-env` | POST | Update system settings via `updateENV` |
| `/v1/system/vector-count` | GET | Get total vector count from VectorDB |
| `/v1/system/export-chats` | GET | Export chat history (JSON, CSV, JSONL) |

Sources: [server/endpoints/api/system/index.js:37-216]()

## Workspace Thread Endpoints

Thread endpoints provide scoped conversation management within workspaces, allowing multiple isolated conversation contexts per workspace.

```mermaid
graph TB
    subgraph "Thread Isolation"
        WS["Workspace<br/>(slug)"]
        T1["WorkspaceThread<br/>(slug_A)"]
        T2["WorkspaceThread<br/>(slug_B)"]
    end
    
    subgraph "Data Association"
        WC["WorkspaceChats<br/>(thread_id)"]
    end
    
    WS --> T1
    WS --> T2
    T1 --> WC
    T2 --> WC
```

**Diagram: Thread Isolation and Chat Association**

The `WorkspaceThread` model allows for partitioning chat history within a single workspace. API endpoints support creating, updating, and deleting these threads.

Sources: [server/endpoints/api/workspaceThread/index.js:21-225](), [frontend/src/models/workspaceThread.js:7-76]()

---

