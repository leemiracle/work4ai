<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · extra page HTTP Transport, OAuth 2.1 & Admin Dashboard · fetched 2026-11-19 -->

# HTTP Transport, OAuth 2.1 & Admin Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin/bun.lock](admin/bun.lock)
- [admin/package.json](admin/package.json)
- [bun.lock](bun.lock)
- [src/commands/auth.ts](src/commands/auth.ts)
- [src/commands/serve-http.ts](src/commands/serve-http.ts)
- [src/core/oauth-provider.ts](src/core/oauth-provider.ts)
- [test/auth-register-client-args.test.ts](test/auth-register-client-args.test.ts)
- [test/e2e/serve-http-oauth.test.ts](test/e2e/serve-http-oauth.test.ts)
- [test/oauth.test.ts](test/oauth.test.ts)
- [test/sources-webhook.test.ts](test/sources-webhook.test.ts)
- [test/sync-trigger-cli.test.ts](test/sync-trigger-cli.test.ts)

</details>



This leaf page details the HTTP transport layer, OAuth 2.1 authentication subsystem, security write fences, rate limiting, Server-Sent Events (SSE) activity feeds, and the embedded single-page application (SPA) admin dashboard for GBrain. These components provide a secure, production-grade API gateway and administrative interface for model context protocol (MCP) clients and operators.

---

## 1. Express Server & HTTP Transport (`runServeHttp`)

The HTTP transport layer is anchored by the `runServeHttp` and `buildServeHttpApp` entry points in `src/commands/serve-http.ts`. It spins up an Express application configured to handle secure MCP JSON-RPC over HTTP, OAuth 2.1 flows, static file serving for the admin SPA, and health check probes [src/commands/serve-http.ts:1-36]().

### Implementation Highlights

- **Middleware stack** includes `cookie-parser` for cookie handling, `express-rate-limit` for request throttling, and custom metrics tracking middleware (`metricsTrackingMiddleware`, `createMetricsCounters`) [src/commands/serve-http.ts:19-29]().

- **Socket tracking (`trackServerSockets`):** For graceful shutdown, individual TCP sockets are tracked via `SocketTracker` so they can be force-closed (`destroyAll()`). This avoids shutdown hangs due to lingering keep-alive connections or open Server-Sent Events streams [src/commands/serve-http.ts:96-133]().

- **Routing structure:**
  - `/mcp`: Accepts MCP JSON-RPC calls authenticated via OAuth bearer tokens (`mountMcp`). These calls are dispatched to registered MCP tools with scope checks [src/commands/serve-http.ts:34](), [src/commands/serve-http-mcp.ts:62-121]().
  - OAuth endpoints under `/authorize`, `/token`, `/register`, and `/revoke` mounted through MCP SDK's OAuth router with extensions for client credentials and PKCE flows (`mountOAuth`) [src/commands/serve-http.ts:31]().
  - `/admin`: Hosts cookie-authenticated admin APIs (`mountAdminApi`) and serves the SPA (`mountSpa`). Also exposes a `/admin/events` Server-Sent Events feed [src/commands/serve-http.ts:32-33]().
  - `/health`: Lightweight unauthenticated health check (`mountHealth`) [src/commands/serve-http.ts:25]().
  - `/webhooks`: Endpoint for receiving webhooks, e.g., GitHub push events, with HMAC verification (`mountWebhooks`) [src/commands/serve-http.ts:35]().

- **Rate limiting and security fences** are enabled per route group (e.g., `createAdminLimiters`, `createWebhookLimiters`) to protect against abuse and enforce authorization boundaries [src/commands/serve-http.ts:30, 35]().

### Data Flow & Code Entity Map: Express Server Routing (`src/commands/serve-http.ts`)

```mermaid
graph TD
  ClientHTTP["Client HTTP Request"] --> ExpressApp["express() app in src/commands/serve-http.ts"]
  ExpressApp --> RouteMatch{"Route router"}
  RouteMatch -->|"/health"| HealthHandler["mountHealth() in serve-http-metrics.ts"]
  RouteMatch -->|"/token, /authorize, /register, /revoke"| OAuthProvider["mountOAuth() calling GBrainOAuthProvider in src/core/oauth-provider.ts"]
  RouteMatch -->|"/mcp"| McpRouter["mountMcp() in src/commands/serve-http-mcp.ts"]
  McpRouter --> Dispatcher["dispatchToolCall() in src/mcp/dispatch.ts"]
  RouteMatch -->|"/admin/api/*"| AdminApi["mountAdminApi() & createRequireAdmin() in src/commands/serve-http-admin-api.ts"]
  RouteMatch -->|"/admin/events"| SseStream["openAdminSseStream() in src/commands/serve-http-admin-api.ts"]
  RouteMatch -->|"/admin/*"| SpaMount["mountSpa() in src/commands/serve-http-spa.ts"]
  RouteMatch -->|"/webhooks/*"| WebhookHandler["mountWebhooks() in src/commands/serve-http-webhooks.ts"]

  style ClientHTTP fill:#none,stroke:#333,stroke-width:2px
  style ExpressApp fill:#none,stroke:#333,stroke-width:2px
  style OAuthProvider fill:#none,stroke:#333,stroke-width:2px
  style McpRouter fill:#none,stroke:#333,stroke-width:2px
  style Dispatcher fill:#none,stroke:#333,stroke-width:2px
  style AdminApi fill:#none,stroke:#333,stroke-width:2px
  style SseStream fill:#none,stroke:#333,stroke-width:2px
  style SpaMount fill:#none,stroke:#333,stroke-width:2px
  style WebhookHandler fill:#none,stroke:#333,stroke-width:2px
```

Sources:
- `src/commands/serve-http.ts:1-55`
- `src/commands/serve-http-mcp.ts:62-63`
- `src/commands/serve-http-webhooks.ts:1-10`

---

## 2. OAuth 2.1 Provider & CLI Integration (`gbrain auth`)

GBrain implements an OAuth 2.1 authorization server `GBrainOAuthProvider` inside `src/core/oauth-provider.ts`, which is a full-featured provider backed by raw SQL compatible with Postgres and PGLite [src/core/oauth-provider.ts:1-16]().

### Supported OAuth Features

- **Client Registration**
  - Supports both **Manual Client Registration** via CLI/admin API (`registerClientManual`), and **Dynamic Client Registration (DCR)** via `/register` endpoint compliant with RFC 7591 (`GBrainClientsStore.registerClient`) [src/core/oauth-provider.ts:8-8, 117-127]().
  - Validates client metadata rigorously at registration via `validateTokenEndpointAuthMethod`, enforcing allowed token endpoint authentication methods (`client_secret_post`, `client_secret_basic`, or `none` for PKCE-only clients) [src/core/oauth-provider.ts:78-133]().
  - The CLI command `gbrain auth register-client` uses `parseRegisterClientArgs` to handle various command-line options, including repeatable flags like `--redirect-uri` [test/auth-register-client-args.test.ts:1-142]().

- **Authorization Code Flow with PKCE**
  - PKCE (Proof Key for Code Exchange) implementation supports public clients (e.g., browsers, custom connectors) [src/core/oauth-provider.ts:9-9]().

- **Client Credentials Flow**
  - Custom support for machine-to-machine tokens implemented internally since MCP SDK does not natively support this grant [src/commands/serve-http.ts:6-7](), [src/core/oauth-provider.ts:10-10]().

- **Token Lifecycle**
  - Implements refresh token rotation and immediate revocation with secure hash storage using `hashToken` and `generateToken` [src/core/oauth-provider.ts:11-13, 29-29]().
  - Maps OAuth token scopes to internal GBrain scopes using `hasScope`, `assertAllowedScopes`, and `filterAllowedScopes` [src/core/oauth-provider.ts:31-38]().

- **Token management CLI (`src/commands/auth.ts`)**
  - CLI commands (`auth create`, `auth list`, `auth revoke`, `auth rescope`, `auth set-min-trust`) allow managing tokens and updating permissions [src/commands/auth.ts:3-10, 130-135]().
  - Uses `withConfiguredSql` to acquire a `BrainEngine` via `createEngine` and run raw SQL queries for token lifecycle operations [src/commands/auth.ts:49-74]().

### Data Flow Diagram & Code Entity Map: OAuth Provider & Token Minting

```mermaid
graph TD
  AuthCliCmd["gbrain auth create (src/commands/auth.ts)"] --> WithSql["withConfiguredSql()"]
  WithSql --> EngineInst["BrainEngine.connect() (src/core/engine.ts)"]
  EngineInst --> TokenMint["insertUnifiedToken() (src/core/token-mint.ts)"]

  HttpTokenReq["POST /token (src/commands/serve-http.ts)"] --> OAuthProv["GBrainOAuthProvider.handleTokenRequest() (src/core/oauth-provider.ts)"]
  OAuthProv --> GrantModel["grantFromRow() / resolveTokenGrant() (src/core/grants/model.ts)"]
  GrantModel --> SqlExec["Raw SQL execution against oauth_clients & oauth_grants"]

  style AuthCliCmd fill:#none,stroke:#333,stroke-width:2px
  style WithSql fill:#none,stroke:#333,stroke-width:2px
  style TokenMint fill:#none,stroke:#333,stroke-width:2px
  style HttpTokenReq fill:#none,stroke:#333,stroke-width:2px
  style OAuthProv fill:#none,stroke:#333,stroke-width:2px
  style SqlExec fill:#none,stroke:#333,stroke-width:2px
```

Sources:
- `src/commands/auth.ts:24-135`
- `src/core/oauth-provider.ts:1-45`
- `src/commands/serve-http.ts:31-42`
- `test/auth-register-client-args.test.ts:1-142`

---

## 3. Write Fences, Scopes & Authorization Boundaries

To enforce secure access and prevent unauthorized cross-tenant data writes or reads, GBrain uses write fences and scope binding embedded in OAuth tokens and client bindings.

### `AgentClientBindings` — Controls enforced per client token [src/core/oauth-provider.ts:60-70]()

| Field | Type | Description |
|---|---|---|
| `boundTools` | `string[]` | Allowlist of permissible MCP tool names the token can invoke [src/core/oauth-provider.ts:61](). |
| `boundSourceId` | `string` | Restricts operations to a single source ID [src/core/oauth-provider.ts:62](). |
| `boundBrainId` | `string` | Restricts to a specific brain instance [src/core/oauth-provider.ts:63](). |
| `boundSlugPrefixes` | `string[]` | Restricts read/write to paths with prefix constraints [src/core/oauth-provider.ts:64](). |
| `boundMaxConcurrent` | `number` | Limits concurrent client calls [src/core/oauth-provider.ts:65](). |
| `budgetUsdPerDay` | `string \| null` | Cost budget limiting agent actions daily [src/core/oauth-provider.ts:66](). |
| `delegatedSlugPrefixes` | `string[] \| null` | Scopes delegated as prefixes for downstream delegation [src/core/oauth-provider.ts:67](). |
| `delegatedNamespace` | `'prefixes' \| 'job'` | Namespace scope delegation mode [src/core/oauth-provider.ts:68](). |
| `allowedOperations` | `string[] \| null` | Explicitly allowed operations for the client [src/core/oauth-provider.ts:69](). |

Sources:
- `src/core/oauth-provider.ts:60-70`

---

## 4. Rate Limiting & Security Middleware

The Express app installs rate limiters on admin and webhook paths via `express-rate-limit` configured in `src/commands/serve-http-admin-limits.ts` and `src/commands/serve-http-webhooks.ts` [src/commands/serve-http.ts:23-35]() to restrict request volume and prevent abuse.

Rate limits dynamically protect:
- Admin login and API routes (`createAdminLimiters`) [src/commands/serve-http.ts:30-32]()
- Webhooks and external notification ingress (`createWebhookLimiters`) [src/commands/serve-http.ts:35-35]()
- Per-IP pre-auth and per-token-id post-auth limits in HTTP transports [src/commands/serve-http.ts:22-30]()

These guards complement token scope checks (`assertAllowedScopes`) to provide layered security [src/commands/auth.ts:26-26]().

Sources:
- `src/commands/serve-http.ts:23-35`
- `src/commands/auth.ts:26-26`

---

## 5. Server-Sent Events (SSE) Live Activity Feed

The server exposes a live event stream at `/admin/events` for real-time telemetry and activity tracking [src/commands/serve-http.ts:9-9]().

### Features

- Implements SSE protocol via `openAdminSseStream` in `src/commands/serve-http-admin-api.ts`, which immediately flushes protocol headers to establish the event stream connection [src/commands/serve-http.ts:59-59]().

- Broadcasts events including:
  - MCP tool call lifecycle events and request latencies [src/commands/serve-http-mcp.ts:50-55]()
  - Minion job queue state changes and execution updates
  - Authentication triggers and token mint actions

This feed is consumed by the admin SPA to reflect live system state.

Sources:
- `src/commands/serve-http.ts:9-9`
- `src/commands/serve-http.ts:59-59`
- `src/commands/serve-http-mcp.ts:50-55`

---

## 6. Admin SPA Dashboard

The admin dashboard is a single-page application (SPA) built with Vite, located in the `admin/` directory [src/commands/serve-http.ts:33-33](). It uses React for its UI components [admin/package.json:10-11]().

### Integration Points

- **Serving:** The SPA assets are served by Express on `/admin/*` routes after passing through cookie-based authentication middleware (`mountSpa`, `mountAdminLogin`) [src/commands/serve-http.ts:32-33]().

- **API Backend:** JSON APIs under `/admin/api/*` route requests to internal operations (`mountAdminApi`) for managing OAuth clients, tokens, and jobs [src/commands/serve-http.ts:32-32]().

- **SSE Feed:** Subscribes to `/admin/events` for real-time updates.

### Admin SPA Views

| View | Description |
|---|---|
| Dashboard | System health, metrics, and brain engine status |
| Agents | OAuth client inspection and token management |
| RequestLog | Audit trail of MCP JSON-RPC requests & latency |
| Calibration | Calibration profile metrics and evaluation |
| JobsWatch | Real-time Minions background job monitor |

### Data Flow Diagram: Admin SPA & Backend Interaction

```mermaid
graph TD
  SPA["Admin React SPA (admin/)"] -->|HTTP requests| ExpressServer["Express Server (src/commands/serve-http.ts)"]
  SPA -->|SSE Stream /admin/events| SSEStream["Event Stream Broadcaster (src/commands/serve-http-admin-api.ts)"]

  ExpressServer --> AdminApi["Admin API Mount (src/commands/serve-http-admin-api.ts)"]
  AdminApi --> Operations["Operations Contract (src/core/operations.ts)"]
  AdminApi --> MinionQueue["MinionQueue (src/core/minions/queue.ts)"]
  AdminApi --> OAuthProvider["GBrainOAuthProvider (src/core/oauth-provider.ts)"]

  style SPA fill:#none,stroke:#333,stroke-width:2px
  style ExpressServer fill:#none,stroke:#333,stroke-width:2px
  style SSEStream fill:#none,stroke:#333,stroke-width:2px
  style AdminApi fill:#none,stroke:#333,stroke-width:2px
  style Operations fill:#none,stroke:#333,stroke-width:2px
  style MinionQueue fill:#none,stroke:#333,stroke-width:2px
  style OAuthProvider fill:#none,stroke:#333,stroke-width:2px
```

Sources:
- `src/commands/serve-http.ts:1-35`
- `src/commands/serve-http-admin-api.ts:1-60`
- `src/core/oauth-provider.ts:1-16`
- `admin/package.json:10-11`

---

## Summary

This section of GBrain’s codebase provides a robust HTTP transport layer with integrated OAuth 2.1 authorization and client credentials support, ensuring secure MCP API interactions. It combines rate limiting, write fences, and token scoping for strict security boundaries. The inclusion of a live SSE telemetry feed and a comprehensive admin SPA allows operators to observe, manage, and control the brain ecosystem's authorization, operations, and background jobs effectively.

Sources:
- `src/commands/serve-http.ts:1-132`
- `src/core/oauth-provider.ts:1-154`
- `src/commands/auth.ts:1-136`
- `test/e2e/serve-http-oauth.test.ts:1-151`
- `admin/package.json:10-11`

---

