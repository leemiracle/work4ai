<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 10 Developer API · fetched 2026-11-19 -->

# Developer API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [collector/utils/files/index.js](collector/utils/files/index.js)
- [collector/utils/files/mime.js](collector/utils/files/mime.js)
- [server/endpoints/api/document/index.js](server/endpoints/api/document/index.js)
- [server/endpoints/api/system/index.js](server/endpoints/api/system/index.js)
- [server/endpoints/api/workspace/index.js](server/endpoints/api/workspace/index.js)
- [server/endpoints/api/workspaceThread/index.js](server/endpoints/api/workspaceThread/index.js)
- [server/swagger/openapi.json](server/swagger/openapi.json)
- [server/utils/agents/ephemeral.js](server/utils/agents/ephemeral.js)
- [server/utils/chats/apiChatHandler.js](server/utils/chats/apiChatHandler.js)
- [server/utils/files/index.js](server/utils/files/index.js)
- [server/utils/files/multer.js](server/utils/files/multer.js)
- [server/utils/files/purgeDocument.js](server/utils/files/purgeDocument.js)

</details>



The Developer API provides programmatic access to AnythingLLM functionality through RESTful HTTP endpoints under the `/v1/*` route prefix. It enables external applications, scripts, and integrations to manage workspaces, upload documents, execute chats, and perform administrative operations. 

This is a parent section covering the programmatic API subsystem. For detailed technical implementation, request schemas, and parameter specifications, refer to the child pages:
- For API architecture and token verification, see [API Overview and Authentication](#10.1).
- For workspace management and chat execution, see [Workspace API Endpoints](#10.2).
- For file ingestion and collector service handling, see [Document API Endpoints](#10.3).
- For user administration and system preference updates, see [Admin API Endpoints](#10.4).
- For drop-in OpenAI client compatibility, see [OpenAI-Compatible API](#10.5).

---

## API Routing and Middleware Architecture

All incoming API requests pass through an Express routing layer defined in `server/endpoints/api/` [server/endpoints/api/workspace/index.js:25-27](). Security and authentication are enforced via the `validApiKey` middleware function [server/utils/middleware/validApiKey.js](), ensuring that unauthenticated requests are rejected before reaching business logic handlers.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Client[ExternalAPIClient] -->|HTTP Request| Router[ExpressRouterEndpoints]
        Router -->|Check API Token| Auth["ApiKeyAuthentication"]
    end

    subgraph "Code Entity Space"
        Router -->|"/v1/workspace/*"| ApiWorkspace["apiWorkspaceEndpoints<br/>server/endpoints/api/workspace/index.js:25"]
        Router -->|"/v1/document/*"| ApiDoc["apiDocumentEndpoints<br/>server/endpoints/api/document/index.js:49"]
        Router -->|"/v1/admin/*"| ApiAdmin["apiAdminEndpoints<br/>server/endpoints/api/admin/index.js:12"]
        Router -->|"/v1/system/*"| ApiSystem["apiSystemEndpoints<br/>server/endpoints/api/system/index.js:13"]
        Router -->|"/v1/openai/*"| ApiOpenAI["apiOpenAICompatibleEndpoints<br/>server/endpoints/api/openai/index.js:16"]
        
        Auth -->|Middleware Validation| ValidKey["validApiKey<br/>server/utils/middleware/validApiKey.js"]
        ValidKey --> ApiWorkspace
        ValidKey --> ApiDoc
        ValidKey --> ApiAdmin
        ValidKey --> ApiSystem
        ValidKey --> ApiOpenAI
    end
```

**Diagram: API Routing and Middleware Architecture bridging Natural Language requests to Express endpoints and `validApiKey` middleware.**

Sources: [server/endpoints/api/workspace/index.js:25-27](), [server/endpoints/api/document/index.js:47-49](), [server/endpoints/api/admin/index.js:12-14](), [server/endpoints/api/system/index.js:13-15](), [server/endpoints/api/openai/index.js:16-17]()

---

## Document Ingestion and Collector Pipeline

When documents are uploaded via the Developer API (`/v1/document/upload`), requests are intercepted by `handleAPIFileUpload` using `multer` [server/utils/files/multer.js:116-130]() and sent to the document collector service (`CollectorApi`) for parsing, text extraction, and vectorization [server/endpoints/api/document/index.js:123-148]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserUpload[FileUploadRequest] -->|Multipart Data| ParseEndpoint["POST /v1/document/upload"]
    end

    subgraph "Code Entity Space"
        ParseEndpoint -->|Middleware| Multer["handleAPIFileUpload<br/>server/utils/files/multer.js:116"]
        Multer -->|Hotdir Storage| Collector[CollectorApi]
        Collector -->|Process Document| ProcessDoc["CollectorApi.processDocument()<br/>server/utils/collectorApi.js"]
        ProcessDoc -->|Store & Embed| DocModel["Document.api.uploadToWorkspace<br/>server/models/documents.js"]
    end
```

**Diagram: Document Ingestion Pipeline mapping file upload requests to `handleAPIFileUpload` and `CollectorApi` entities.**

Sources: [server/endpoints/api/document/index.js:52-175](), [server/utils/files/multer.js:116-130]()

---

## Summary of Endpoint Groups

The Developer API exposes several distinct functional domains, summarized below:

| Endpoint Subpath | Domain | Primary Controller File | Child Page Reference |
|------------------|--------|-------------------------|----------------------|
| `/v1/auth`, `/v1/system/env-dump` | Authentication & System | `server/endpoints/api/system/index.js` | [API Overview and Authentication](#10.1) |
| `/v1/workspace/*`, `/v1/workspace/:slug/thread/*` | Workspaces & Threads | `server/endpoints/api/workspace/index.js` | [Workspace API Endpoints](#10.2) |
| `/v1/document/*` | Document Management | `server/endpoints/api/document/index.js` | [Document API Endpoints](#10.3) |
| `/v1/admin/*` | System Administration | `server/endpoints/api/admin/index.js` | [Admin API Endpoints](#10.4) |
| `/v1/openai/*` | OpenAI Compatibility | `server/endpoints/api/openai/index.js` | [OpenAI-Compatible API](#10.5) |

For complete request and response JSON examples, OpenAPI schemas, and error codes, consult the corresponding child pages or inspect `server/swagger/openapi.json` [server/swagger/openapi.json:1-12]().

Sources: [server/swagger/openapi.json:1-12](), [server/endpoints/api/system/index.js:13-15](), [server/endpoints/api/workspace/index.js:25-27](), [server/endpoints/api/document/index.js:47-49](), [server/endpoints/api/admin/index.js:12-14](), [server/endpoints/api/openai/index.js:16-17]()

---

