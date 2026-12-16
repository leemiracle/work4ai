<!-- source: DeepWiki mcp.deepwiki.com · repo daytonaio/daytona · page 14 Proxy System · fetched 2026-11-13 -->

# Proxy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/otel-collector/exporter/internal/config/resolver.go](apps/otel-collector/exporter/internal/config/resolver.go)
- [apps/proxy/.env](apps/proxy/.env)
- [apps/proxy/cmd/proxy/config/config.go](apps/proxy/cmd/proxy/config/config.go)
- [apps/proxy/cmd/proxy/main.go](apps/proxy/cmd/proxy/main.go)
- [apps/proxy/go.mod](apps/proxy/go.mod)
- [apps/proxy/go.sum](apps/proxy/go.sum)
- [apps/proxy/pkg/proxy/auth.go](apps/proxy/pkg/proxy/auth.go)
- [apps/proxy/pkg/proxy/auth_callback.go](apps/proxy/pkg/proxy/auth_callback.go)
- [apps/proxy/pkg/proxy/get_sandbox_build_target.go](apps/proxy/pkg/proxy/get_sandbox_build_target.go)
- [apps/proxy/pkg/proxy/get_sandbox_target.go](apps/proxy/pkg/proxy/get_sandbox_target.go)
- [apps/proxy/pkg/proxy/get_snapshot_target.go](apps/proxy/pkg/proxy/get_snapshot_target.go)
- [apps/proxy/pkg/proxy/proxy.go](apps/proxy/pkg/proxy/proxy.go)
- [apps/proxy/pkg/proxy/warning_page.go](apps/proxy/pkg/proxy/warning_page.go)
- [apps/proxy/pkg/proxy/warning_page_test.go](apps/proxy/pkg/proxy/warning_page_test.go)
- [libs/common-go/pkg/cache/redis_cache.go](libs/common-go/pkg/cache/redis_cache.go)
- [libs/common-go/pkg/errors/convert_openapi_error.go](libs/common-go/pkg/errors/convert_openapi_error.go)

</details>



The Proxy System is a Go-based reverse proxy service that provides HTTP/WebSocket access to sandboxes through subdomain-based routing. It runs as a standalone service on port 4000, handling authentication, caching, activity tracking, and request forwarding to runner services. The proxy acts as the primary entry point for all sandbox access, implementing a 5-method authentication fallback chain and a 4-layer Redis caching system for performance optimization.

This page covers the proxy service architecture, request routing, authentication mechanisms, caching strategy, and WebSocket connection management. For related topics, see [SSH Access](#7.4) for SSH-based access, [Preview URLs and Proxy Authentication](#7.3) for URL format and signed tokens, and [Runner System](#13) for the backend sandbox execution infrastructure.

## Proxy Architecture and Request Flow

The proxy service is implemented as a Gin-based HTTP server in [apps/proxy/pkg/proxy/proxy.go](). It initializes with configuration from environment variables, sets up Redis or in-memory caching, and registers middleware for error handling, CORS, graceful shutdown, and optional preview warnings.

**Proxy Struct and Dependencies**

```mermaid
graph TB
    ProxyStruct["Proxy struct (apps/proxy/pkg/proxy/proxy.go)"]
    Config["config *config.Config"]
    SecureCookie["secureCookie *securecookie.SecureCookie"]
    APIClient["apiclient *apiclient.APIClient"]
    
    Caches["Cache Layers (common_cache.ICache)"]
    RunnerCache["runnerCache ICache[RunnerInfo]"]
    SandboxRunnerCache["sandboxRunnerCache ICache[RunnerInfo]"]
    SandboxPublicCache["sandboxPublicCache ICache[bool]"]
    AuthKeyValidCache["sandboxAuthKeyValidCache ICache[bool]"]
    LastActivityCache["sandboxLastActivityUpdateCache ICache[bool]"]
    
    ProxyStruct --> Config
    ProxyStruct --> SecureCookie
    ProxyStruct --> APIClient
    ProxyStruct --> Caches
    
    Caches --> RunnerCache
    Caches --> SandboxRunnerCache
    Caches --> SandboxPublicCache
    Caches --> AuthKeyValidCache
    Caches --> LastActivityCache
    
    RedisImpl["RedisCache[T] (libs/common-go/pkg/cache/redis_cache.go)"]
    MapImpl["MapCache[T] (libs/common-go/pkg/cache)"]
    
    RunnerCache -.->|"if Redis != nil"| RedisImpl
    RunnerCache -.->|"else"| MapImpl
```

The `Proxy` struct maintains five distinct caches, each with different TTL values and purposes. The `secureCookie` field uses HMAC-based signing via `securecookie.New` to encode/decode authentication cookies, preventing tampering. The `apiclient` communicates with the main Daytona API for sandbox metadata, runner info, and authentication validation.

Sources: [apps/proxy/pkg/proxy/proxy.go:58-69](), [apps/proxy/pkg/proxy/proxy.go:71-112](), [apps/proxy/cmd/proxy/config/config.go:21-36]()

**Request Routing Patterns**

The proxy supports several URL patterns, each triggering different routing logic:

| URL Pattern | Description | Handler |
|---|---|---|
| `{port}-{sandboxId}.{domain}/*path` | Subdomain-based access to specific sandbox port | `GetProxyTarget(ctx)` |
| `{domain}/toolbox/{sandboxId}/*path` | Toolbox API requests via path prefix | `GetProxyTarget(ctx)` with `IS_TOOLBOX_REQUEST_KEY` |
| `{domain}/snapshots/{id}/build-logs` | Snapshot build logs (direct to API) | `getSnapshotTarget` |
| `{domain}/sandboxes/{id}/build-logs` | Sandbox build logs (direct to API) | `getSandboxBuildTarget` |
| `{domain}/callback` | OIDC authentication callback | `AuthCallback` |
| `{domain}/health` | Health check endpoint | Returns `200 OK` with version |

**Main Request Flow with Middleware Pipeline**

```mermaid
sequenceDiagram
    participant Client
    participant ShutdownWg as "shutdownWg sync.WaitGroup"
    participant Recovery as "common_errors.Recovery()"
    participant ErrorMiddleware as "ErrorMiddleware"
    participant CORS as "CORS Middleware"
    participant WarningPage as "browserWarningMiddleware"
    participant RouteHandler as "router.Any(/*path)"
    participant GetProxyTarget as "GetProxyTarget (apps/proxy/pkg/proxy/get_sandbox_target.go)"
    
    Client->>ShutdownWg: Request arrives
    ShutdownWg->>ShutdownWg: shutdownWg.Add(1)
    ShutdownWg->>Recovery: defer cleanup via ConnectionMonitor
    
    Recovery->>ErrorMiddleware: Panic recovery wrapper
    ErrorMiddleware->>CORS: Handle errors with 500 response
    CORS->>CORS: Set Access-Control-* headers
    
    alt PreviewWarningEnabled
        CORS->>WarningPage: Check browser UA
        alt Is browser && !hasAcceptedWarning
            WarningPage-->>Client: 200 OK with warning page HTML
        end
    end
    
    WarningPage->>RouteHandler: Continue to route
    RouteHandler->>RouteHandler: parseHost(Request.Host)
    
    alt Valid subdomain format
        RouteHandler->>GetProxyTarget: GetProxyTarget(ctx)
        GetProxyTarget->>GetProxyTarget: Authenticate, getSandboxRunnerInfo
        GetProxyTarget-->>RouteHandler: targetURL, headers
        RouteHandler->>Client: Reverse Proxy to Runner
    else Path starts with /toolbox/
        RouteHandler->>GetProxyTarget: GetProxyTarget(ctx) with IS_TOOLBOX_REQUEST_KEY=true
        GetProxyTarget-->>RouteHandler: targetURL (toolbox base)
        RouteHandler->>Client: Reverse Proxy with path rewrite
    end
    
    Client->>ShutdownWg: Response complete
    ShutdownWg->>ShutdownWg: stopActivityPoll(ctx)
    ShutdownWg->>ShutdownWg: shutdownWg.Done()
```

The middleware pipeline ensures graceful shutdown by tracking active requests in a `sync.WaitGroup`. The `ConnectionMonitor` wrapper detects WebSocket hijacking and connection closes, triggering cleanup that stops activity polling goroutines via `stopActivityPoll`.

Sources: [apps/proxy/pkg/proxy/proxy.go:114-243](), [apps/proxy/pkg/proxy/proxy.go:48-56](), [apps/proxy/pkg/proxy/get_sandbox_target.go:24-46]()

For details, see [Proxy Architecture and Request Flow](#14.1).

## Proxy Caching Strategy

The proxy implements a multi-layer caching system to minimize API calls and improve response times. Each cache has a distinct purpose and TTL tuned to balance freshness with performance.

**Cache Layers and TTL Values**

| Cache | Key Format | Value Type | TTL | Purpose |
|---|---|---|---|---|
| `runnerCache` | `proxy:runner-info:{runnerId}` | `RunnerInfo` | 2 minutes | Cache runner API URL and key by runner ID |
| `sandboxRunnerCache` | `proxy:sandbox-runner-info:{sandboxId}` | `RunnerInfo` | 2 minutes | Cache runner info by sandbox ID |
| `sandboxPublicCache` | `proxy:sandbox-public:{sandboxId}` | `bool` | 1 hour | Cache whether sandbox is publicly accessible |
| `sandboxAuthKeyValidCache` | `proxy:sandbox-auth-key-valid:{sandboxId}:{authKey}` | `bool` | 2 minutes | Cache auth token validation results |
| `sandboxLastActivityUpdateCache` | `proxy:sandbox-last-activity-update:{sandboxId}` | `bool` | 45 seconds | Throttle activity update API calls |

If Redis is configured in `config.Redis`, the proxy uses `common_cache.NewRedisCache`. Otherwise, it falls back to `common_cache.NewMapCache`, an in-memory implementation.

Sources: [apps/proxy/pkg/proxy/proxy.go:84-112](), [apps/proxy/pkg/proxy/get_sandbox_target.go:124-161](), [apps/proxy/pkg/proxy/get_sandbox_target.go:163-201](), [libs/common-go/pkg/cache/redis_cache.go:36-73]()

For details, see [Proxy Caching Strategy](#14.2).

## Proxy Authentication Flow

The proxy implements a 6-method authentication fallback chain for private sandbox access. Methods are tried in order, and if all fail, the proxy redirects to an OIDC login flow.

**Authentication Chain**

1.  **Bearer Token**: Checks `Authorization: Bearer {token}` header via `getBearerToken`.
2.  **Auth Key Header**: Checks `X-Daytona-Preview-Token` header.
3.  **Auth Key Query Param**: Checks `DAYTONA_SANDBOX_AUTH_KEY` query parameter.
4.  **Secure Cookie**: Checks `daytona-sandbox-auth-{sandboxId}` cookie.
5.  **Signed Preview URL Token**: Validates a signed token extracted from the subdomain via `getSandboxIdFromSignedPreviewUrlToken`.
6.  **OIDC Flow**: Redirects to OIDC provider with PKCE challenge if other methods fail.

The `AuthCallback` handler in [apps/proxy/pkg/proxy/auth_callback.go]() processes the OIDC response, exchanges the code for a token using PKCE `code_verifier`, and sets the secure authentication cookie upon success.

Sources: [apps/proxy/pkg/proxy/auth.go:17-105](), [apps/proxy/pkg/proxy/auth.go:115-140](), [apps/proxy/pkg/proxy/auth_callback.go:25-131]()

For details, see [Proxy Authentication Flow](#14.3).

## WebSocket Connection Management

The proxy supports WebSocket connections for real-time sandbox communication (terminal, LSP, etc.). WebSocket handling requires special connection monitoring to ensure graceful shutdown and activity tracking.

**Activity Tracking and Connection Monitoring**

The `ConnectionMonitor` monitors hijacked connections. When a connection starts, `GetProxyTarget` initiates `updateLastActivity`. A cleanup function is registered in the Gin context via `ACTIVITY_POLL_STOP_KEY` and is called by `stopActivityPoll` when the request finishes or the connection is closed.

Sources: [apps/proxy/pkg/proxy/proxy.go:48-56](), [apps/proxy/pkg/proxy/proxy.go:128-134](), [apps/proxy/pkg/proxy/get_sandbox_target.go:88-96]()

For details, see [WebSocket Connection Management](#14.4).

## Custom Preview Proxy Deployment

The proxy service can be deployed as a standalone component with custom configurations for specific organizations or domains.

**Deployment Configuration**

| Config Field | Source | Purpose |
|---|---|---|
| `PROXY_API_KEY` | `envconfig:"PROXY_API_KEY"` | Key for proxy-to-API communication |
| `COOKIE_DOMAIN` | `envconfig:"COOKIE_DOMAIN"` | Base domain for auth cookies |
| `OIDC` | `envconfig:"OIDC"` | OIDC provider configuration for user login |
| `PREVIEW_WARNING_ENABLED` | `envconfig:"PREVIEW_WARNING_ENABLED"` | Toggle for the browser warning page |

The proxy also serves a customizable browser warning page defined in [apps/proxy/pkg/proxy/warning_page.go]() to alert users visiting preview URLs. Users can bypass this warning by clicking a button that sets the `daytona-preview-page-accepted` cookie.

Sources: [apps/proxy/cmd/proxy/config/config.go:21-36](), [apps/proxy/pkg/proxy/warning_page.go:25-53](), [apps/proxy/pkg/proxy/warning_page.go:107-112]()

For details, see [Custom Preview Proxy Deployment](#14.5).

---

