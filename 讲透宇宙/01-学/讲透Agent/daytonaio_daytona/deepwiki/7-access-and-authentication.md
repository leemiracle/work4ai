<!-- source: DeepWiki mcp.deepwiki.com · repo daytonaio/daytona · page 7 Access and Authentication · fetched 2026-11-13 -->

# Access and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/api-key/api-key.controller.ts](apps/api/src/api-key/api-key.controller.ts)
- [apps/api/src/api-key/api-key.entity.ts](apps/api/src/api-key/api-key.entity.ts)
- [apps/api/src/api-key/api-key.module.ts](apps/api/src/api-key/api-key.module.ts)
- [apps/api/src/api-key/api-key.service.ts](apps/api/src/api-key/api-key.service.ts)
- [apps/api/src/api-key/dto/api-key-list.dto.ts](apps/api/src/api-key/dto/api-key-list.dto.ts)
- [apps/api/src/auth/api-key.strategy.ts](apps/api/src/auth/api-key.strategy.ts)
- [apps/api/src/auth/jwt.strategy.ts](apps/api/src/auth/jwt.strategy.ts)
- [apps/api/src/auth/utils/handle-auth-error.util.ts](apps/api/src/auth/utils/handle-auth-error.util.ts)
- [apps/runner/pkg/api/server.go](apps/runner/pkg/api/server.go)
- [libs/api-client-go/api_api_keys.go](libs/api-client-go/api_api_keys.go)
- [libs/api-client-go/model_api_key_list.go](libs/api-client-go/model_api_key_list.go)
- [libs/api-client-python-async/daytona_api_client_async/api/api_keys_api.py](libs/api-client-python-async/daytona_api_client_async/api/api_keys_api.py)
- [libs/api-client-python-async/daytona_api_client_async/models/api_key_list.py](libs/api-client-python-async/daytona_api_client_async/models/api_key_list.py)
- [libs/api-client-python/daytona_api_client/api/api_keys_api.py](libs/api-client-python/daytona_api_client/api/api_keys_api.py)
- [libs/api-client-python/daytona_api_client/models/api_key_list.py](libs/api-client-python/daytona_api_client/models/api_key_list.py)
- [libs/api-client/src/api/api-keys-api.ts](libs/api-client/src/api/api-keys-api.ts)
- [libs/api-client/src/models/api-key-list.ts](libs/api-client/src/models/api-key-list.ts)
- [libs/common-go/pkg/errors/http.go](libs/common-go/pkg/errors/http.go)
- [libs/common-go/pkg/errors/middleware.go](libs/common-go/pkg/errors/middleware.go)

</details>



This page covers the authentication methods, access control, and security mechanisms used to secure the Daytona platform and provide access to sandboxes. Daytona employs a multi-layered security model that includes OIDC-based user authentication, API keys for programmatic access, and specialized gateways for SSH and terminal access.

## Overview of Authentication

Daytona uses a centralized authentication strategy managed by the `AuthModule` in the API backend [apps/api/src/auth/auth.module.ts:24-82](). The system supports multiple authentication strategies, primarily OIDC/JWT for user-facing interfaces and API keys for internal components and programmatic usage.

### Authentication Flow Architecture

```mermaid
graph TD
    subgraph "Clients"
        Dashboard["Web Dashboard"]
        CLI["Daytona CLI"]
        SDK["Daytona SDK"]
    end

    subgraph "API Gateway / Auth Layer"
        GlobalGuard["GlobalAuthGuard"]
        APIKeyStrat["ApiKeyStrategy"]
        JWTStrat["JwtStrategy"]
    end

    subgraph "Identity Providers"
        OIDC["OIDC Provider (Dex/Auth0/etc)"]
    end

    subgraph "Internal Services"
        Runner["Runner Service"]
        Proxy["Proxy Service"]
        SSH["SSH Gateway"]
    end

    Dashboard -->|JWT| JWTStrat
    CLI -->|API Key / JWT| APIKeyStrat
    SDK -->|API Key| APIKeyStrat
    
    JWTStrat --> OIDC
    APIKeyStrat -->|Validate| DB[(PostgreSQL)]
    APIKeyStrat -->|Cache| Redis[(Redis)]

    InternalServices["Internal Components"] -->|System API Keys| APIKeyStrat
```

Sources: [apps/api/src/auth/api-key.strategy.ts:49-61](), [apps/api/src/auth/jwt.strategy.ts:26-49](), [apps/api/src/auth/auth.module.ts:26-30]()

## Authentication Methods

Daytona supports several methods for identifying and authorizing requests:

- **OAuth2 / OIDC**: The primary method for user authentication. The system fetches OpenID configuration from a discovery URL [apps/api/src/auth/auth.module.ts:48-57]().
- **JWT Tokens**: Used by the dashboard and CLI. Tokens are validated using `RS256` algorithms and a remote JWK set [apps/api/src/auth/jwt.strategy.ts:45-48](). The `JwtStrategy` handles user provisioning upon the first successful login [apps/api/src/auth/jwt.strategy.ts:73-81]().
- **API Keys**: Used for programmatic access via SDKs and for communication between internal components. The `ApiKeyStrategy` handles validation and caching [apps/api/src/auth/api-key.strategy.ts:75-98]().

For details, see [Authentication Methods](#7.1).

## API Keys and Scopes

API keys in Daytona are associated with a specific organization and user. They provide a secure way to access the Daytona API without requiring interactive OIDC flows. API keys are stored as hashes (`keyHash`) in the database for security [apps/api/src/api-key/api-key.entity.ts:23-24]().

### API Key Types
The `ApiKeyStrategy` distinguishes between several types of keys:
- **User API Keys**: Created by users for SDK or CLI usage. These are validated against the database and cached in Redis [apps/api/src/auth/api-key.strategy.ts:109-122]().
- **System API Keys**: Static keys for internal services like `sshGateway.apiKey`, `proxy.apiKey`, and `otelCollector.apiKey` [apps/api/src/auth/api-key.strategy.ts:79-92]().
- **Runner API Keys**: Used by the `RunnerService` to identify specific runner instances [apps/api/src/auth/api-key.strategy.ts:161-169]().
- **Region Proxy/SSH Keys**: Specific keys used by regional infrastructure to authenticate back to the central API [apps/api/src/auth/api-key.strategy.ts:177-205]().

### Permissions and Lifecycles
API keys are assigned specific `OrganizationResourcePermission` scopes [apps/api/src/api-key/api-key.entity.ts:36-41](). They can have expiration dates [apps/api/src/api-key/api-key.entity.ts:49-50](), and the system automatically invalidates them if the user's permissions are revoked [apps/api/src/api-key/api-key.service.ts:160-175]().

For details, see [API Keys and Scopes](#7.2).

## Sandbox Access Mechanisms

Once authenticated to the platform, users can access their sandboxes through several specialized channels:

### Preview URLs and Proxy Authentication
The Proxy service provides web access to ports running inside sandboxes. It handles authentication via multiple methods to ensure only authorized users can view private preview URLs. The Runner service also exposes a proxy endpoint for toolbox requests [apps/runner/pkg/api/server.go:149]().

For details, see [Preview URLs and Proxy Authentication](#7.3).

### SSH Access
Daytona includes an SSH Gateway that allows users to connect to their sandboxes using standard SSH clients. Authentication is performed using tokens passed to the gateway, which are then validated against the API via `ApiKeyStrategy` with a `region-ssh-gateway` role [apps/api/src/auth/api-key.strategy.ts:192-205]().

For details, see [SSH Access](#7.4).

### Web Terminal Access
For a browser-based terminal experience, Daytona provides access to sandboxes on port `22222`. This allows the dashboard to provide an integrated terminal without requiring local SSH configuration. The Runner API protects these endpoints using `middlewares.AuthMiddleware` [apps/runner/pkg/api/server.go:120]().

For details, see [Web Terminal Access](#7.5).

## Security Infrastructure

The system includes proactive defense mechanisms against brute-force and unauthorized access:

| Component | Role | Code Entity |
|-----------|------|-------------|
| **Redis Cache** | Caches API key validation results | `ApiKeyStrategy.validateToken` [apps/api/src/auth/api-key.strategy.ts:110-122]() |
| **Failed Auth Tracker** | Tracks and limits failed authentication attempts by IP | `FailedAuthTrackerService` [apps/api/src/auth/failed-auth-tracker.service.ts:27-40]() |
| **Auth Rate Limiter** | Blocks requests early if an IP is flagged | `FailedAuthRateLimitMiddleware` [apps/api/src/common/middleware/failed-auth-rate-limit.middleware.ts:25-33]() |
| **Error Handler** | Standardizes auth error responses | `handleAuthError` [apps/api/src/auth/utils/handle-auth-error.util.ts:12-25]() |

### Code-to-System Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserAuth["User Authentication"]
        InternalAuth["Service-to-Service Auth"]
        BruteForceProtection["Brute Force Protection"]
        RunnerAuth["Runner Security"]
    end

    subgraph "Code Entity Space"
        JWT["JwtStrategy (RS256)"]
        AK["ApiKeyStrategy"]
        FAT["FailedAuthTrackerService"]
        RM["FailedAuthRateLimitMiddleware"]
        RPS["middlewares.AuthMiddleware (Go)"]
    end

    UserAuth --> JWT
    InternalAuth --> AK
    BruteForceProtection --> FAT
    BruteForceProtection --> RM
    RunnerAuth --> RPS
```

Sources: [apps/api/src/auth/jwt.strategy.ts:26](), [apps/api/src/auth/api-key.strategy.ts:49](), [apps/api/src/auth/failed-auth-tracker.service.ts:19](), [apps/runner/pkg/api/server.go:120](), [apps/api/src/common/middleware/failed-auth-rate-limit.middleware.ts:25]()

---

