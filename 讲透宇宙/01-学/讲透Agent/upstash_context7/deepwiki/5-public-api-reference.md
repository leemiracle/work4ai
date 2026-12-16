<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 5 Public API Reference · fetched 2026-11-13 -->

# Public API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api-guide.mdx](docs/api-guide.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/sdks/ts/commands/search.mdx](docs/sdks/ts/commands/search.mdx)
- [docs/search-api.mdx](docs/search-api.mdx)

</details>



This document provides comprehensive technical documentation for the Context7 Public API, which exposes RESTful HTTP endpoints for programmatic access to library documentation and search functionality. The API enables developers to integrate Context7's LLM-powered documentation retrieval into custom applications, scripts, and tools without using the MCP protocol.

For specific endpoint documentation, see [Search Libraries Endpoint](#5.1) and [Get Context Endpoint](#5.2). For authentication details and rate limit information, see [Authentication and Rate Limits](#5.4). For error handling, see [Error Handling and Status Codes](#5.5).

For SDK-based integration, see [TypeScript SDK](#6). For MCP protocol integration, see [MCP Tools Reference](#4). For integration with Vercel AI SDK, see [AI SDK Tools](#7).

## Base URL and API Version

All API requests use the base URL:

```
https://context7.com/api
```

The current API version is `v2`, and all endpoints are prefixed with `/v2`:

```
https://context7.com/api/v2/libs/search
https://context7.com/api/v2/context
```

Sources: [docs/docs.json:184-185]()

## API Architecture Overview

The Context7 Public API consists of core endpoints that work together to provide documentation retrieval and library management. The following diagram shows the request flow and data model:

### System Interaction Diagram

```mermaid
graph TB
    Client["HTTP Client"]
    
    subgraph "API Endpoints"
        SearchEndpoint["/v2/libs/search<br/>GET"]
        ContextEndpoint["/v2/context<br/>GET"]
        AddEndpoint["/v2/add/*<br/>POST"]
        MetricsEndpoint["/v2/libs/metrics<br/>GET"]
    end
    
    subgraph "Request Parameters"
        SearchParams["libraryName: string<br/>query: string"]
        ContextParams["libraryId: string<br/>query: string<br/>type: json|txt"]
        AddParams["repo/openapi/website/llmstxt"]
    end
    
    subgraph "Response Types"
        SearchResponse["SearchResponse<br/>results: Library[]"]
        ContextResponseJSON["ContextResponse<br/>codeSnippets: CodeSnippet[]<br/>infoSnippets: InfoSnippet[]"]
        ContextResponseTXT["text/plain<br/>Markdown-formatted"]
    end
    
    subgraph "Authentication"
        BearerAuth["Authorization: Bearer ctx7sk-..."]
    end
    
    Client -->|"Search request"| SearchParams
    SearchParams --> SearchEndpoint
    BearerAuth -.->|"Optional"| SearchEndpoint
    SearchEndpoint --> SearchResponse
    
    SearchResponse -->|"Extract Library.id"| ContextParams
    Client -->|"Context request"| ContextParams
    ContextParams --> ContextEndpoint
    BearerAuth -.->|"Required"| ContextEndpoint
    
    ContextEndpoint -->|"type=json"| ContextResponseJSON
    ContextEndpoint -->|"type=txt"| ContextResponseTXT

    Client -->|"Add request"| AddParams
    AddParams --> AddEndpoint
    BearerAuth -.->|"Required"| AddEndpoint
```

**Two-Step Workflow:**

1.  **Library Resolution**: Use `/v2/libs/search` to find the correct library ID from a natural language library name. For details, see [Search Libraries Endpoint](#5.1).
2.  **Documentation Retrieval**: Use `/v2/context` with the library ID to retrieve relevant documentation. For details, see [Get Context Endpoint](#5.2).

Sources: [docs/api-guide.mdx:103-139]()

## Authentication

API requests require authentication using an API key. Include your API key in the `Authorization` header:

```http
Authorization: Bearer CONTEXT7_API_KEY
```

**Authentication Status:**

| Status | Rate Limits | Custom Configuration |
|--------|-------------|---------------------|
| Unauthenticated | Low limits | Not available |
| Authenticated | Plan-based limits | Available |

API keys are obtained from the Context7 dashboard at `https://context7.com/dashboard`. All API keys begin with the prefix `ctx7sk-`.

For detailed authentication configuration and OAuth flow documentation, see [Authentication and Rate Limits](#5.4).

Sources: [docs/api-guide.mdx:6-14]()

## Endpoints Overview

The primary endpoints available in the Public API are:

| Endpoint | Method | Purpose | Authentication |
|----------|--------|---------|----------------|
| `/v3/search` | GET | Search all Context7 documentation with one request [docs/api-guide.mdx:20-20]() | Optional |
| `/v2/libs/search` | GET | Search for libraries by name [docs/api-guide.mdx:21-21]() | Optional |
| `/v2/context` | GET | Retrieve documentation snippets for a library [docs/api-guide.mdx:22-22]() | Required |
| `/v1/refresh` | POST | Refresh a library's documentation [docs/api-guide.mdx:23-23]() | Required |
| `/v2/add/repo/github` | POST | Submit a GitHub repository for processing [docs/api-guide.mdx:28-28]() | Required |
| `/v2/add/repo/gitlab` | POST | Submit a GitLab repository for processing [docs/api-guide.mdx:29-29]() | Required |
| `/v2/add/repo/bitbucket` | POST | Submit a Bitbucket repository for processing [docs/api-guide.mdx:30-30]() | Required |
| `/v2/add/openapi` | POST | Submit an OpenAPI spec by URL [docs/api-guide.mdx:32-32]() | Required |
| `/v2/add/openapi-upload` | POST | Upload an OpenAPI spec file [docs/api-guide.mdx:33-33]() | Required |
| `/v2/add/llmstxt` | POST | Submit an `llms.txt` file [docs/api-guide.mdx:34-34]() | Required |
| `/v2/add/website` | POST | Submit a website for crawling [docs/api-guide.mdx:35-35]() | Required |

Sources: [docs/api-guide.mdx:19-37]()

## Request/Response Flow Diagram

The following diagram maps the complete request-response cycle with actual schema types and HTTP status codes:

### Endpoint Interaction Flow

```mermaid
sequenceDiagram
    participant Client
    participant SearchAPI as "/v2/libs/search"
    participant ContextAPI as "/v2/context"
    participant Backend as "Context7 Backend"
    
    Note over Client,Backend: Step 1: Library Search
    Client->>SearchAPI: GET ?libraryName=react&query=hooks
    SearchAPI->>Backend: Validate params
    
    alt Success
        Backend->>SearchAPI: LLM-powered ranking
        SearchAPI->>Client: 200 SearchResponse<br/>results: Library[]
    else Rate Limit
        SearchAPI->>Client: 429 RateLimitError<br/>RateLimit-* headers
    else Service Error
        SearchAPI->>Client: 503 ServiceUnavailableError
    end
    
    Note over Client,Backend: Step 2: Documentation Retrieval
    Client->>ContextAPI: GET ?libraryId=/facebook/react&query=hooks&type=json
    ContextAPI->>Backend: Validate libraryId format
    
    alt Library Finalized
        Backend->>ContextAPI: LLM reranking
        ContextAPI->>Client: 200 ContextResponse<br/>codeSnippets + infoSnippets
    else Not Finalized
        ContextAPI->>Client: 202 AcceptedError
    else Redirected
        ContextAPI->>Client: 301 RedirectError<br/>redirectUrl: string
    else Not Found
        ContextAPI->>Client: 404 NotFoundError
    else Access Denied
        ContextAPI->>Client: 403 ForbiddenError
    end
```

Sources: [docs/api-guide.mdx:103-139]()

## Data Models

### Library Schema

The `Library` type represents metadata about a library in the Context7 system:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Library identifier in format `/owner/repo` |
| `title` | `string` | Display name of the library |
| `description` | `string` | Short description |
| `branch` | `string` | Git branch being tracked |
| `state` | `enum` | Processing state: `finalized`, `initial`, `processing`, `error`, `delete` |
| `stars` | `integer` | GitHub stars count |
| `versions` | `string[]` | Available version tags |

Sources: [docs/api-guide.mdx:120-121]()

### Snippet Schemas

Documentation context is returned as two types of snippets:

1.  **CodeSnippet**: Represents a code example with associated metadata like `codeLanguage`, `codeTitle`, and `codeList` containing the actual content.
2.  **InfoSnippet**: Represents textual documentation content, including `breadcrumb` navigation and the `content` body.

Sources: [docs/api-guide.mdx:91-98]()

## Library ID Format

A **library ID** is the URL path of the library on `context7.com`. For example, if the library page is at `https://context7.com/websites/uploadcare`, its ID is `/websites/uploadcare`. This ID works for every endpoint that accepts a `libraryId` or `libraryName` [docs/api-guide.mdx:39-41]().

**Standard Formats:**
- **GitHub repository**: `/vercel/next.js` [docs/api-guide.mdx:46-46]()
- **GitLab / Bitbucket / generic Git repo**: `/<owner>/<repo>` (same shape as GitHub) [docs/api-guide.mdx:47-47]()
- **Website**: `/websites/uploadcare` [docs/api-guide.mdx:48-48]()
- **`llms.txt` source**: `/llmstxt/<source>` [docs/api-guide.mdx:49-49]()
- **npm / package source**: `/packages/<name>` or `/npm/<name>` [docs/api-guide.mdx:50-50]()
- **Uploaded docs**: `/docs/<name>` [docs/api-guide.mdx:51-51]()

You can pin a specific version with either `/owner/repo/<version>` or `/owner/repo@<version>`:
```
/vercel/next.js/v15.1.8
/vercel/next.js@v15.1.8
```

If you don't know the ID for a library, you can find it on [context7.com](https://context7.com) (the URL path of the library page **is** the ID) or call [Search Library](/api-reference/search/search-for-libraries) and use the `id` from the response [docs/api-guide.mdx:54-63]().

Sources: [docs/api-guide.mdx:39-63]()

## HTTP Status Codes

The API uses standard HTTP status codes to indicate success or failure:

| Code | Name | Description |
|------|------|-------------|
| 200 | OK | Successful request |
| 202 | Accepted | Resource is being processed; retry later |
| 301 | Moved Permanently | Resource moved; follow the `redirectUrl` |
| 401 | Unauthorized | Invalid or missing API key |
| 402 | Payment Required | Spending limit reached |
| 403 | Forbidden | Access denied to private resource |
| 404 | Not Found | Library or resource does not exist |
| 429 | Too Many Requests | Rate limit exceeded |
| 503 | Service Unavailable | Temporary search failure, can be retried |

Sources: [docs/api-guide.mdx:69-70]()

## Child Pages

- [Search Libraries Endpoint](#5.1) — GET /v2/libs/search endpoint with LLM-powered ranking and library metadata
- [Get Context Endpoint](#5.2) — GET /v2/context endpoint returning code snippets and info snippets with reranking
- [Add Library Endpoints](#5.3) — POST endpoints for adding GitHub, GitLab, Bitbucket repos, OpenAPI specs, websites, and llms.txt files
- [Authentication and Rate Limits](#5.4) — API key authentication (ctx7sk prefix), OAuth 2.0, rate limiting tiers, and error codes
- [Error Handling and Status Codes](#5.5) — HTTP status codes (200, 202, 301, 401, 403, 404, 429), error response formats, and redirect handling
- [API Best Practices](#5.6) — Two-step workflow, response type selection (json/txt), and efficient library ID usage

---

