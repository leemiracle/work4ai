<!-- source: DeepWiki mcp.deepwiki.com · repo daytonaio/daytona · page 9 REST API Reference · fetched 2026-11-19 -->

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/sandbox/controllers/sandbox.controller.ts](apps/api/src/sandbox/controllers/sandbox.controller.ts)
- [libs/api-client-go/.openapi-generator/FILES](libs/api-client-go/.openapi-generator/FILES)
- [libs/api-client-go/api/openapi.yaml](libs/api-client-go/api/openapi.yaml)
- [libs/api-client-go/api_sandbox.go](libs/api-client-go/api_sandbox.go)
- [libs/api-client-python-async/.openapi-generator/FILES](libs/api-client-python-async/.openapi-generator/FILES)
- [libs/api-client-python-async/daytona_api_client_async/__init__.py](libs/api-client-python-async/daytona_api_client_async/__init__.py)
- [libs/api-client-python-async/daytona_api_client_async/api/sandbox_api.py](libs/api-client-python-async/daytona_api_client_async/api/sandbox_api.py)
- [libs/api-client-python-async/daytona_api_client_async/models/__init__.py](libs/api-client-python-async/daytona_api_client_async/models/__init__.py)
- [libs/api-client-python/.openapi-generator/FILES](libs/api-client-python/.openapi-generator/FILES)
- [libs/api-client-python/daytona_api_client/__init__.py](libs/api-client-python/daytona_api_client/__init__.py)
- [libs/api-client-python/daytona_api_client/api/sandbox_api.py](libs/api-client-python/daytona_api_client/api/sandbox_api.py)
- [libs/api-client-python/daytona_api_client/models/__init__.py](libs/api-client-python/daytona_api_client/models/__init__.py)
- [libs/api-client/src/.openapi-generator/FILES](libs/api-client/src/.openapi-generator/FILES)
- [libs/api-client/src/api/sandbox-api.ts](libs/api-client/src/api/sandbox-api.ts)
- [libs/api-client/src/models/index.ts](libs/api-client/src/models/index.ts)

</details>



This document provides comprehensive reference documentation for the Daytona REST API, including endpoint organization, authentication patterns, auto-generated client libraries, and the OpenAPI specification. For practical usage examples of the SDK wrappers around this API, see [SDK Reference](#8). For detailed authentication flows, see [Access and Authentication](#7).

## API Architecture Overview

The Daytona REST API is defined using OpenAPI 3.0 and serves as the primary interface for all platform operations. The API runs on port 3000 by default and provides endpoints for managing sandboxes, snapshots, organizations, regions, and other platform resources.

```mermaid
graph TB
    subgraph "API Specification"
        OpenAPISpec["openapi.yaml<br/>OpenAPI 3.0 Specification"]
    end
    
    subgraph "Code Generation"
        Generator["OpenAPI Generator<br/>openapi-generator.tech"]
    end
    
    subgraph "Generated TypeScript Client"
        TSClient["@daytonaio/api-client<br/>libs/api-client/src/"]
        TSApis["API Classes:<br/>AdminApi, ApiKeysApi,<br/>SandboxApi, etc."]
        TSModels["Model Classes:<br/>CreateSandbox,<br/>Sandbox, etc."]
    end
    
    subgraph "Generated Python Sync Client"
        PyClient["daytona-api-client<br/>libs/api-client-python/"]
        PyApis["API Classes:<br/>AdminApi, ApiKeysApi,<br/>SandboxApi, etc."]
        PyModels["Model Classes:<br/>CreateSandbox,<br/>Sandbox, etc."]
    end
    
    subgraph "Generated Python Async Client"
        PyAsyncClient["daytona-api-client-async<br/>libs/api-client-python-async/"]
        PyAsyncApis["API Classes:<br/>AdminApi, ApiKeysApi,<br/>SandboxApi, etc."]
        PyAsyncModels["Model Classes:<br/>CreateSandbox,<br/>Sandbox, etc."]
    end
    
    subgraph "Generated Go Client"
        GoClient["api-client-go<br/>libs/api-client-go/"]
        GoApis["API Files:<br/>api_admin.go,<br/>api_sandbox.go, etc."]
        GoModels["Model Files:<br/>model_sandbox.go, etc."]
    end
    
    OpenAPISpec --> Generator
    Generator --> TSClient
    Generator --> PyClient
    Generator --> PyAsyncClient
    Generator --> GoClient
    
    TSClient --> TSApis
    TSClient --> TSModels
    PyClient --> PyApis
    PyClient --> PyModels
    PyAsyncClient --> PyAsyncApis
    PyAsyncClient --> PyAsyncModels
    GoClient --> GoApis
    GoClient --> GoModels
```

**Sources:** [libs/api-client-go/api/openapi.yaml:1-12](), [libs/api-client/src/.openapi-generator/FILES:1-208](), [libs/api-client-python/.openapi-generator/FILES:1-160](), [libs/api-client-python-async/.openapi-generator/FILES:1-160](), [libs/api-client-go/.openapi-generator/FILES:1-207]()

## OpenAPI Specification

The API is defined in `libs/api-client-go/api/openapi.yaml` following the OpenAPI 3.0 standard.

| Property | Value |
|----------|-------|
| OpenAPI Version | 3.0.0 |
| API Version | 1.0 |
| Title | Daytona |
| Description | Daytona AI platform API Docs |
| Default Base URL | http://localhost:3000 |
| Contact Email | support@daytona.com |
| Contact URL | https://www.daytona.io |

The specification includes complete definitions for all endpoints, request/response schemas, authentication mechanisms, and data models used throughout the platform. For details, see [OpenAPI Specification](#9.4).

**Sources:** [libs/api-client-go/api/openapi.yaml:1-14]()

## Authentication

The API supports multiple authentication methods. All authenticated endpoints use the `security` property in the OpenAPI specification to indicate required authentication.

### Authentication Schemes

| Scheme | Type | Location | Description |
|--------|------|----------|-------------|
| `bearer` | HTTP Bearer | Authorization Header | API Key authentication using Bearer token |
| `oauth2` | OAuth2 | Authorization Header | OIDC authentication with scopes: openid, profile, email |

Most endpoints require either Bearer token authentication (API keys) or OAuth2 authentication. The `X-Daytona-Organization-ID` header is used with JWT tokens to specify the organization context.

**Sources:** [libs/api-client-go/api/openapi.yaml:53-58](), [libs/api-client-go/api/openapi.yaml:65-72]()

## API Endpoint Categories

The API organizes endpoints into logical categories, each represented by a dedicated API class in the generated clients.

```mermaid
graph LR
    subgraph "Resource Management"
        SandboxApi["SandboxApi<br/>/sandbox/*"]
        SnapshotsApi["SnapshotsApi<br/>/snapshots/*"]
        VolumesApi["VolumesApi<br/>/volumes/*"]
        RunnersApi["RunnersApi<br/>/runners/*"]
        RegionsApi["RegionsApi<br/>/regions/*"]
    end
    
    subgraph "Organization & Access"
        OrganizationsApi["OrganizationsApi<br/>/organizations/*"]
        ApiKeysApi["ApiKeysApi<br/>/api-keys/*"]
        UsersApi["UsersApi<br/>/users/*"]
    end
    
    subgraph "Platform Operations"
        JobsApi["JobsApi<br/>/jobs/*"]
        AuditApi["AuditApi<br/>/audit/*"]
        ConfigApi["ConfigApi<br/>/config"]
        HealthApi["HealthApi<br/>/health"]
    end
```

**Sources:** [libs/api-client/src/.openapi-generator/FILES:4-21](), [libs/api-client-python/daytona_api_client/__init__.py:26-43]()

### Endpoint Category Reference

| API Category | Base Path | Primary Operations | Generated Class Names |
|--------------|-----------|-------------------|----------------------|
| **Config** | `/config` | Get platform configuration | `ConfigApi`, `ConfigController_getConfig` |
| **API Keys** | `/api-keys` | Create, list, retrieve, delete API keys | `ApiKeysApi`, `createApiKey`, `listApiKeys`, `deleteApiKey` |
| **Organizations** | `/organizations` | Manage organizations, members, roles, quotas | `OrganizationsApi`, `createOrganization`, `listOrganizations` |
| **Regions** | `/regions` | Create and manage infrastructure regions | `RegionsApi`, `createRegion`, `listAvailableRegions` |
| **Sandboxes** | `/sandbox` | Create, start, stop, resize, delete sandboxes | `SandboxApi`, `createSandbox`, `listSandboxes` |
| **Snapshots** | `/snapshots` | Create and manage snapshot templates | `SnapshotsApi`, `createSnapshot`, `listSnapshots` |
| **Runners** | `/runners` | Manage runner infrastructure | `RunnersApi`, `createRunner`, `listRunners` |
| **Volumes** | `/volumes` | Create and manage persistent volumes | `VolumesApi`, `createVolume`, `listVolumes` |
| **Jobs** | `/jobs` | Query asynchronous job status | `JobsApi`, `getJob`, `listJobs` |
| **Audit** | `/audit` | Retrieve audit logs | `AuditApi`, `listAuditLogs` |
| **Users** | `/users` | Manage user accounts and profiles | `UsersApi`, `createUser`, `getUser` |
| **Preview** | `/preview` | Generate preview URLs and access tokens | `PreviewApi`, `getPreviewUrl` |
| **Health** | `/health` | Health check endpoints | `HealthApi`, `check` |

For a detailed breakdown of each endpoint, including request and response schemas, see [API Endpoints](#9.2).

**Sources:** [libs/api-client-go/api/openapi.yaml:16-30](), [libs/api-client-go/api/openapi.yaml:95-123](), [libs/api-client-go/api/openapi.yaml:226-247]()

## Auto-Generated API Clients

All API clients are automatically generated from the OpenAPI specification using [OpenAPI Generator](https://openapi-generator.tech). This ensures consistency across languages and keeps clients synchronized with API changes.

### Client Package Reference

| Language | Package Name | Import Path | API Classes |
|----------|--------------|-------------|-------------|
| **TypeScript** | `@daytonaio/api-client` | `import { SandboxApi } from '@daytonaio/api-client'` | `libs/api-client/src/api/*.ts` |
| **Python (Sync)** | `daytona-api-client` | `from daytona_api_client import SandboxApi` | `libs/api-client-python/daytona_api_client/api/*.py` |
| **Python (Async)** | `daytona-api-client-async` | `from daytona_api_client_async import SandboxApi` | `libs/api-client-python-async/daytona_api_client_async/api/*.py` |
| **Go** | `api-client-go` | `import apiclient "github.com/daytonaio/daytona/libs/api-client-go"` | `libs/api-client-go/api_*.go` |

For more information on using these clients, refer to [Generated API Clients](#9.3).

**Sources:** [libs/api-client/src/.openapi-generator/FILES:1-25](), [libs/api-client-python/.openapi-generator/FILES:1-26](), [libs/api-client-go/.openapi-generator/FILES:1-21]()

## Key Resource Controllers

The backend logic for these endpoints is implemented in NestJS controllers.

### Sandbox Controller
Handles all operations related to sandboxes, including creation, state management, and resource scaling.
- **File:** [apps/api/src/sandbox/controllers/sandbox.controller.ts:103-146]()
- **Primary Method:** `listSandboxes` ([apps/api/src/sandbox/controllers/sandbox.controller.ts:130-146]())

### API Keys Controller
Manages the lifecycle of API keys used for programmatic access.
- **Endpoints:** `/api-keys`, `/api-keys/current`, `/api-keys/{name}`
- **Sources:** [libs/api-client-go/api/openapi.yaml:30-123]()

## Common Request/Response Patterns

### Organization Context Header
Most authenticated endpoints accept the `X-Daytona-Organization-ID` header when using JWT authentication to specify which organization context the request should operate in.

**Sources:** [libs/api-client-go/api/openapi.yaml:37-41](), [apps/api/src/sandbox/controllers/sandbox.controller.ts:100]()

### Pagination
List endpoints that return large datasets support pagination. The current standard is moving towards the `ListSandboxesResponseDto` which provides advanced filtering and ordering.

**Sources:** [apps/api/src/sandbox/controllers/sandbox.controller.ts:136-139](), [libs/api-client/src/models/list-sandboxes-response.ts]()

## Child Pages

For detailed information on specific areas of the REST API, please refer to the following child pages:

- [API Overview](#9.1) — Introduction to the REST API, versioning, and base URL configuration.
- [API Endpoints](#9.2) — Detailed documentation of all API endpoints organized by domain.
- [Generated API Clients](#9.3) — Using auto-generated API clients in multiple languages.
- [OpenAPI Specification](#9.4) — Reference for the OpenAPI 3.0 specification and generating custom clients.

---

