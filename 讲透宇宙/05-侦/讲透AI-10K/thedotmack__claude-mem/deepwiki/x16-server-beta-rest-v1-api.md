<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page Server Beta REST V1 API · fetched 2026-11-19 -->

# Server Beta REST V1 API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [src/server/generation/providers/OpenRouterObservationProvider.ts](src/server/generation/providers/OpenRouterObservationProvider.ts)
- [src/server/mcp/recall-mcp-server.ts](src/server/mcp/recall-mcp-server.ts)
- [src/server/routes/v1/ServerV1PostgresRoutes.ts](src/server/routes/v1/ServerV1PostgresRoutes.ts)
- [src/shared/openrouter-attribution.ts](src/shared/openrouter-attribution.ts)
- [src/shared/openrouter-token-compatibility.ts](src/shared/openrouter-token-compatibility.ts)
- [tests/fixtures/claude-mem-issue-3712.md](tests/fixtures/claude-mem-issue-3712.md)
- [tests/server/connect-keys.test.ts](tests/server/connect-keys.test.ts)
- [tests/server/data-deletion.test.ts](tests/server/data-deletion.test.ts)
- [tests/server/mcp/recall-mcp-server.test.ts](tests/server/mcp/recall-mcp-server.test.ts)
- [tests/server/runtime/server-mcp-http-routes.test.ts](tests/server/runtime/server-mcp-http-routes.test.ts)
- [tests/shared/openrouter-attribution.test.ts](tests/shared/openrouter-attribution.test.ts)
- [tests/shared/openrouter-token-compatibility.test.ts](tests/shared/openrouter-token-compatibility.test.ts)
- [tests/worker/openrouter-provider.test.ts](tests/worker/openrouter-provider.test.ts)

</details>



The Server Beta REST V1 API is the modern, scalable interface for the `claude-mem` persistent memory system. Unlike the legacy worker API, the V1 API is designed for multi-tenant, production-grade deployments using Postgres for storage and BullMQ/Redis (or Valkey) for asynchronous processing [src/server/routes/v1/ServerV1PostgresRoutes.ts:33-35](). It is mounted under the `/v1` prefix and provides high-performance endpoints for session management, event recording, and memory retrieval [docs/api.md:3-5]().

## Authentication and Security

The API supports two primary authentication modes, with the server-beta runtime utilizing Postgres-backed authentication logic [src/server/routes/v1/ServerV1PostgresRoutes.ts:153-162]().

### API Key Mode
In production environments, `api-key` mode is the standard [docs/api.md:31-31]().
*   **Headers**: The API requires `Authorization: Bearer <key>` [docs/api.md:31-31]().
*   **Scopes**: Access is gated by a scope-based system. `memories:read` is required for GET/search routes, while `memories:write` is required for POST/DELETE routes [src/server/routes/v1/ServerV1PostgresRoutes.ts:153-162]().
*   **Key Minting**: Write-scoped keys can mint new read-only keys for MCP clients via `POST /v1/keys` [docs/api.md:57-60]().

### Local Dev Mode
This mode allows unauthenticated access for development, typically originating from the loopback interface [src/server/routes/v1/ServerV1PostgresRoutes.ts:59-59]().
*   **Bypass Conditions**: Enabled via the `allowLocalDevBypass` option in the route configuration [src/server/routes/v1/ServerV1PostgresRoutes.ts:155-162]().

**Sources:** [src/server/routes/v1/ServerV1PostgresRoutes.ts:153-162](), [docs/api.md:31-32](), [tests/server/connect-keys.test.ts:56-60]()

---

## API Entity Relationship
The following diagram bridges Natural Language concepts to the Postgres-backed Code Entities and the underlying data structures defined in the repository layer.

**Diagram: Server Beta Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Project["Project Context"]
        Session["Agent Session"]
        Event["Interaction Event"]
        Observation["Extracted Memory"]
        Auth["Access Control"]
        Audit["System Audit"]
    end

    subgraph "Code Entity Space (Postgres Repositories)"
        P_Repo["PostgresProjectsRepository"]
        S_Repo["PostgresServerSessionsRepository"]
        E_Repo["PostgresAgentEventsRepository"]
        O_Repo["PostgresObservationRepository"]
        A_Repo["PostgresAuthRepository"]
        D_Repo["PostgresDataDeletionRepository"]
    end

    Project --- P_Repo
    Session --- S_Repo
    Event --- E_Repo
    Observation --- O_Repo
    Auth --- A_Repo
    Audit --- D_Repo

    A_Repo -->|"verifies keys for"| P_Repo
    P_Repo -->|"scoped container for"| S_Repo
    S_Repo -->|"logs"| E_Repo
    E_Repo -->|"extraction source for"| O_Repo
    D_Repo -->|"purges"| O_Repo
```
**Sources:** [src/storage/postgres/index.ts:32-44](), [src/storage/postgres/data-deletion.ts:18-19](), [src/server/routes/v1/ServerV1PostgresRoutes.ts:8-20]()

---

## Endpoint Reference

### Session and Project Management
Sessions track the lifecycle of an AI agent's interaction with a project.

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/v1/sessions/start` | Creates a new session within a project [docs/api.md:12-12](). |
| `POST` | `/v1/sessions/:id/end` | Marks a session as finished and triggers summarization [docs/api.md:13-13](). |
| `GET` | `/v1/projects` | Lists all projects available to the authenticated team [docs/api.md:9-9](). |
| `DELETE` | `/v1/projects/:projectId/memory` | Purges all observations and events from a project while keeping the project shell [docs/api.md:28-28](). |

### Event Pipeline and Generation
Events are the raw inputs (tool uses, assistant messages) from which memories are extracted.

*   **Generation Control**: `POST /v1/events` accepts a `generate` query flag. If `false`, the event is recorded but no extraction job is queued [src/server/routes/v1/ServerV1PostgresRoutes.ts:73-76]().
*   **Wait Semantics**: Using `?wait=true` causes the request to poll for the terminal status of the resulting `PostgresObservationGenerationJob` for up to 30 seconds [src/server/routes/v1/ServerV1PostgresRoutes.ts:81-87](). The `waitForTerminalJob` function [src/server/routes/v1/ServerV1PostgresRoutes.ts:89-116]() implements this polling logic.
*   **Batch Ingestion**: `POST /v1/events/batch` allows multiple events to be recorded in a single call [docs/api.md:16-16]().

**Diagram: Request Flow & Generation Semantics**
```mermaid
sequenceDiagram
    participant C as REST Client
    participant S as ServerV1PostgresRoutes
    participant I as IngestEventsService
    participant Q as BullMQ (Redis)
    participant W as Generation Worker

    C->>S: POST /v1/events?generate=true&wait=true
    S->>I: ingestEvents.enqueueEvent()
    I->>Q: Enqueue Generation Job
    alt wait == true
        S->>S: waitForTerminalJob() poll
        Note over S: Max 30s poll interval
    end
    Note over Q, W: Async Processing
    W->>W: LLM Extraction
    W->>S: Mark Job 'completed'
    S-->>C: 201 Created (with Job Status)
```
**Sources:** [src/server/routes/v1/ServerV1PostgresRoutes.ts:89-116](), [src/server/routes/v1/ServerV1PostgresRoutes.ts:123-131](), [docs/api.md:81-93]()

### Memory and Search
The V1 API provides structured access to generated observations and search capabilities.

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/v1/search` | Performs full-text search over memories [docs/api.md:21-21](). |
| `POST` | `/v1/context` | Returns observations and a concatenated context string for prompt injection [docs/api.md:22-22](). |
| `DELETE` | `/v1/memories/:id` | Deletes a single specific observation [docs/api.md:27-27](). |

### Remote MCP Endpoint
The `/v1/mcp` endpoint implements the Model Context Protocol over streamable HTTP [src/server/routes/v1/ServerV1PostgresRoutes.ts:46-50](). The `createRecallMcpServer` function [src/server/mcp/recall-mcp-server.ts:140-161]() is responsible for creating this server.
*   **Tools**: Exposes `search`, `context`, and `recent` tools to MCP clients like Claude Code [src/server/mcp/recall-mcp-server.ts:39-80](). The `dispatchToolCall` function [src/server/mcp/recall-mcp-server.ts:99-134]() handles routing these tool calls to the `RecallBackend` [src/server/mcp/recall-mcp-server.ts:25-33]().
*   **Security**: Read-only access bound to the API key's team and project scope [src/server/mcp/recall-mcp-server.ts:11-14](). This is verified during the setup of `ServerV1PostgresRoutes` [tests/server/runtime/server-mcp-http-routes.test.ts:73-82]().

**Diagram: MCP Tooling and Backend Interaction**
```mermaid
graph TD
    subgraph "MCP Client (e.g., Claude Code)"
        MCPClient["Client"]
    end

    subgraph "Server Beta REST API"
        V1MCPRoute["/v1/mcp (Streamable HTTP)"]
        RecallMCP["createRecallMcpServer()"]
        DispatchTool["dispatchToolCall()"]
    end

    subgraph "Postgres Repositories (RecallBackend)"
        AuthRepo["PostgresAuthRepository"]
        ObsRepo["PostgresObservationRepository"]
        ProjRepo["PostgresProjectsRepository"]
    end

    MCPClient -- "listTools(), callTool()" --> V1MCPRoute
    V1MCPRoute -- "connects to" --> RecallMCP
    RecallMCP -- "calls" --> DispatchTool
    DispatchTool -- "search(), context(), recent()" --> RecallBackend[RecallBackend Interface]
    RecallBackend --> ObsRepo
    RecallBackend --> ProjRepo
    V1MCPRoute -- "authenticates with" --> AuthRepo
```
**Sources:** [src/server/routes/v1/ServerV1PostgresRoutes.ts:46-50](), [src/server/mcp/recall-mcp-server.ts:140-161](), [src/server/mcp/recall-mcp-server.ts:39-80](), [src/server/mcp/recall-mcp-server.ts:99-134](), [src/server/mcp/recall-mcp-server.ts:25-33](), [tests/server/runtime/server-mcp-http-routes.test.ts:73-82]()

---

## Implementation Details

### Usage Metering and Quotas
The V1 routes include optional middleware for production guardrails [docs/api.md:33-47]().
*   **Rate Limiting**: `CLAUDE_MEM_RATE_LIMIT_PER_MIN` restricts requests per API key [docs/api.md:38-39](). This is enforced by `requireRateLimit` middleware [src/server/routes/v1/ServerV1PostgresRoutes.ts:29-29]().
*   **Monthly Caps**: Quotas can be enforced for total requests or provider tokens per team [docs/api.md:40-44](). `requireMonthlyQuota` middleware [src/server/routes/v1/ServerV1PostgresRoutes.ts:29-29]() handles this.
*   **Usage Tracking**: `GET /v1/usage` returns current month totals for requests and observations [docs/api.md:49-53](). The `meterRequests` middleware [src/server/routes/v1/ServerV1PostgresRoutes.ts:30-30]() records usage events.

### Data Deletion (Forget)
The `PostgresDataDeletionRepository` implements the "right-to-erasure" path [src/storage/postgres/data-deletion.ts:3-6]().
*   **Cascading Deletes**: Deleting an observation or event automatically removes associated `observation_sources` [src/storage/postgres/data-deletion.ts:5-6]().
*   **Project Purge**: The `purgeProjectMemory` method clears observations, jobs, events, and sessions within a single transaction while preserving the project shell [src/storage/postgres/data-deletion.ts:35-53](). This is exposed via `DELETE /v1/projects/:projectId/memory` [docs/api.md:28-28]() and `DELETE /v1/memories/:id` [docs/api.md:27-27](). Tests confirm that deletion is scoped to the authenticated team and project [tests/server/data-deletion.test.ts:114-131]().

### OpenRouter Token Compatibility
The `OpenRouterObservationProvider` [src/server/generation/providers/OpenRouterObservationProvider.ts:43-43]() used in the server beta runtime includes logic to handle `max_tokens` vs `max_completion_tokens` compatibility issues with certain OpenAI-compatible endpoints, particularly those that mimic OpenRouter's behavior.
*   **Automatic Retry**: If an initial request to an OpenRouter-compatible API fails with a specific error message indicating that `max_tokens` is unsupported and `max_completion_tokens` should be used instead [src/shared/openrouter-token-compatibility.ts:1-23](), the system automatically retries the request with the corrected parameter name [src/shared/openrouter-token-compatibility.ts:25-61]().
*   **Error Classification**: The `isMaxCompletionTokensCompatibilityError` function [src/shared/openrouter-token-compatibility.ts:1-23]() identifies these specific errors, allowing for a targeted retry mechanism. This ensures broader compatibility with various LLM providers that might have slight variations in their API specifications [tests/shared/openrouter-token-compatibility.test.ts:16-23]().
*   **Attribution Headers**: OpenRouter attribution headers are consistently applied across both worker and server runtimes to ensure correct tracking on the OpenRouter platform [src/shared/openrouter-attribution.ts:56-74]().

**Sources:** [src/server/routes/v1/ServerV1PostgresRoutes.ts:29-31](), [src/storage/postgres/data-deletion.ts:1-54](), [docs/api.md:33-53](), [src/server/generation/providers/OpenRouterObservationProvider.ts:43-43](), [src/shared/openrouter-token-compatibility.ts:1-23](), [src/shared/openrouter-token-compatibility.ts:25-61](), [tests/shared/openrouter-token-compatibility.test.ts:16-23](), [src/shared/openrouter-attribution.ts:56-74](), [tests/server/data-deletion.test.ts:114-131]()

---

